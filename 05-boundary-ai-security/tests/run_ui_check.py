"""Mock DOM + real localhost API. Not a browser acceptance test."""
import os,subprocess,threading
from lab import Lab,create_server,ROOT
lab=Lab();server=create_server(lab,0)
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    env={**os.environ,"LAB_BASE":f"http://127.0.0.1:{server.server_port}","LAB_OPERATOR":lab.tokens["operator"],"LAB_AUDITOR":lab.tokens["auditor"]}
    subprocess.run(["node","tests/ui_check.mjs"],cwd=ROOT,env=env,check=True)
finally:
    server.shutdown();server.server_close()
