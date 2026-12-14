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

def prompt_admin_password():
    print("Press Return twice for a blank test password, or enter 12–256 characters. Terminal hides what you type. Press Control+C to cancel.",flush=True)
    while True:
        password=getpass.getpass("New MVP1 admin password: ")
        if password and not 12<=len(password)<=256:
            print("Leave the password blank or use 12–256 characters. Try again.",flush=True)
            continue
        if password!=getpass.getpass("Confirm new MVP1 admin password: "):
            print("The passwords did not match. Enter the new password again.",flush=True)
            continue
        return password


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",required=True);p.add_argument("--initialize",action="store_true");p.add_argument("--slots",type=int,choices=range(2,5),default=2);p.add_argument("--confirm-synthetic",action="store_true")
    p.add_argument("--local-key-file",type=Path)
    p.add_argument("--reset-admin",choices=[f"tester-{i:02d}" for i in range(1,5)])
    a=p.parse_args()
    if a.reset_admin and a.initialize:p.error("Admin recovery requires an existing workspace")
    if not a.confirm_synthetic:p.error("Fictional data only")
    root=Path(a.data_dir).expanduser()
    if a.initialize:
        root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if root.is_symlink() or root.stat().st_uid!=os.getuid() or root.stat().st_mode&0o077:
        p.error("Use owner-only cohort folder")
    manifest=root/"cohort.json"
    if a.initialize and any(root.iterdir()):
        p.error("Initial setup requires an empty cohort folder")
    if not a.initialize:
        config=read_manifest(manifest)
    if a.local_key_file:
        from local_store import _private_file
        key_file=a.local_key_file.expanduser()
        key_dir=key_file.parent
        key_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
        if key_dir.is_symlink() or key_dir.stat().st_uid!=os.getuid() or key_dir.stat().st_mode&0o077:
            p.error("Use an owner-only key directory")
        if a.initialize:
            try:
                fd=os.open(key_file,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            except FileExistsError:
                pass
            else:
                with os.fdopen(fd,"w") as key:
                    key.write(secrets.token_urlsafe(48))
                    key.flush()
                    os.fsync(key.fileno())
        master=_private_file(key_file,128).decode("ascii")
        if len(master)<32:
            p.error("Local cohort key is invalid")
    else:
        master=getpass.getpass("Cohort owner passphrase: ")
        if len(master)<16:
            p.error("At least 16 characters required")
        if a.initialize and master!=getpass.getpass("Confirm passphrase: "):
            p.error("Passphrases differ")
    if a.initialize:
        config={"salt":secrets.token_hex(32),"slots":[f"tester-{i:02d}" for i in range(1,a.slots+1)]}
        with os.fdopen(os.open(manifest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:json.dump(config,f)
    lock=os.open(root/"cohort.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        st=os.fstat(lock)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077:raise ValueError("Owner-only cohort lock required")
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(lock)
        p.error("Stop MVP1 in its original Terminal window before continuing")
    except BaseException:os.close(lock);raise
    if a.reset_admin:
        try:
            from local_store import LocalStore
            from serve import REGISTER,SPEC
            from data_plane import password_hash
            slot=a.reset_admin
            if slot not in config["slots"]:p.error("Workspace not found")
            with LocalStore(root/slot,REGISTER,SPEC) as store:
                dp=store.unlock(derive(master,config["salt"],slot))
                users=dp.db.execute("""SELECT u.id,u.username,m.assessment_id FROM users u
                    JOIN membership m ON m.user_id=u.id WHERE m.role='owner'
                    AND m.active=1 AND u.active=1 AND u.username=?""",(slot+"-owner",)).fetchall()
                if len(users)!=1:p.error("Original admin account unavailable")
                user=users[0]
                password=prompt_admin_password()
                salt=secrets.token_bytes(16)
                with dp.db:
                    dp.db.execute("UPDATE users SET salt=?,password=? WHERE id=?",(salt,password_hash(password,salt),user["id"]))
                    dp.db.execute("DELETE FROM sessions WHERE user_id=?",(user["id"],))
                    dp._audit(user["assessment_id"],user["id"],"local admin password recovered",user["id"])
                store.checkpoint()
                print("Admin username:",user["username"],flush=True)
        except (KeyboardInterrupt,EOFError):
            print("\nAdmin setup cancelled.",file=sys.stderr)
            raise SystemExit(1) from None
        finally:
            os.close(lock)
        return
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
