"""Launch independent encrypted fictional UAT slots, with shared local inference."""
import argparse, base64, fcntl, stat, getpass, hashlib, hmac, json, os, secrets, signal, subprocess, sys, time
from pathlib import Path

def derive(master,salt,slot):
    key=hashlib.scrypt(master.encode(),salt=bytes.fromhex(salt),n=32768,r=8,p=1,dklen=32,maxmem=128*1024*1024)
    return base64.urlsafe_b64encode(hmac.digest(key,("TCI-cohort:"+slot).encode(),"sha256")).decode()

def worker(root,master,salt,slot,initialize,port=0):
    p=subprocess.Popen([sys.executable,str(Path(__file__).with_name("cohort_worker.py"))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    try:
        p.stdin.write(json.dumps(dict(vault=str(root/slot),passphrase=derive(master,salt,slot),slot=slot,initialize=initialize,port=port)))
        p.stdin.close()
        line=p.stdout.readline()
        if not line:raise RuntimeError("Worker failed to start")
        return p,json.loads(line)
    except BaseException:
        p.terminate();p.wait();raise

def read_manifest(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        st=os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077 or st.st_size>4096:raise ValueError("Owner-only cohort manifest required")
        with os.fdopen(fd,"r",closefd=False) as f:config=json.load(f)
    finally:os.close(fd)
    slots=config.get("slots");salt=config.get("salt")
    if set(config)!={"salt","slots"} or not isinstance(salt,str) or len(salt)!=64 or len(bytes.fromhex(salt))!=32 or not isinstance(slots,list) or not 2<=len(slots)<=4 or slots!=[f"tester-{i:02d}" for i in range(1,len(slots)+1)]:raise ValueError("Invalid cohort manifest")
    return config

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",required=True);p.add_argument("--initialize",action="store_true");p.add_argument("--slots",type=int,choices=range(2,5),default=2);p.add_argument("--confirm-synthetic",action="store_true")
    a=p.parse_args()
    if not a.confirm_synthetic:p.error("Fictional data only")
    root=Path(a.data_dir).expanduser()
    if a.initialize:root.mkdir(mode=0o700,parents=True,exist_ok=False)
    if root.is_symlink() or root.stat().st_uid!=os.getuid() or root.stat().st_mode&0o077:raise ValueError("Use owner-only cohort folder")
    manifest=root/"cohort.json"
    master=getpass.getpass("Cohort owner passphrase: ")
    if len(master)<16:raise ValueError("At least 16 characters required")
    if a.initialize:
        if master!=getpass.getpass("Confirm passphrase: "):raise ValueError("Passphrases differ")
        config={"salt":secrets.token_hex(32),"slots":[f"tester-{i:02d}" for i in range(1,a.slots+1)]}
        with os.fdopen(os.open(manifest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:json.dump(config,f)
    else:config=read_manifest(manifest)
    lock=os.open(root/"cohort.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        st=os.fstat(lock)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077:raise ValueError("Owner-only cohort lock required")
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BaseException:os.close(lock);raise
    running=[]
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(0))
    try:
        for slot in config["slots"]:
            if slot not in [f"tester-{i:02d}" for i in range(1,5)]:raise ValueError("Invalid slot")
            child,ready=worker(root,master,config["salt"],slot,a.initialize)
            running.append(child);print(json.dumps(ready),flush=True)
        while all(x.poll() is None for x in running):time.sleep(1)
        raise RuntimeError("A cohort worker stopped")
    except KeyboardInterrupt:pass
    finally:
        for child in running:
            if child.poll() is None:child.terminate()
        for child in running:child.wait()
        os.close(lock)
if __name__=="__main__":main()
