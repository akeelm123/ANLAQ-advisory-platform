"""One independent, loopback-only fictional UAT workspace."""
import json, sys, secrets, signal
from dashboard_persistent import LocalStore, ROLES, REGISTER, SPEC, DashboardWorkspaceStore, make_server

def main():
    cfg=json.load(sys.stdin)
    with LocalStore(cfg["vault"],REGISTER,SPEC) as store:
        credentials={}
        if cfg["initialize"]:
            if store.current.exists() or store.saltfile.exists():raise ValueError("Vault already exists")
            accounts={r:(cfg["slot"]+"-"+r,secrets.token_urlsafe(24)) for r in ROLES}
            aid=store.initialize(cfg["passphrase"],accounts,title="Fictional UAT "+cfg["slot"])
            workspace=DashboardWorkspaceStore(store,aid,True)
            credentials=dict(zip(("username","password"),accounts["assessor"]))
        else:
            store.unlock(cfg["passphrase"])
            rows=store.dp.db.execute("SELECT id FROM assessments").fetchall()
            if len(rows)!=1:raise ValueError("Expected dedicated UAT workspace")
            workspace=DashboardWorkspaceStore(store,rows[0]["id"])
        signal.signal(signal.SIGTERM,lambda *_:sys.exit(0))
        with make_server(workspace,cfg["port"],True) as server:
            print(json.dumps({"url":f"http://127.0.0.1:{server.server_port}","slot":cfg["slot"],**credentials}),flush=True)
            server.serve_forever()
if __name__=="__main__":main()
