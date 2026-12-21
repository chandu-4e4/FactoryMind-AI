"""Run the dashboard and JSON API with Python 3.10+; no pip installs."""
import argparse, json, mimetypes, os, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from factorymind.engine import ExecutionOrchestrationAgent, Memory
from factorymind.usd import export

ROOT=Path(__file__).resolve().parent
def make_handler(engine):
    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self,data,content_type,status=200,filename=None):
            self.send_response(status); self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(data))); self.send_header("Cache-Control","no-store")
            if filename: self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
            self.end_headers(); self.wfile.write(data)
        def send_json(self,obj,status=200): self.send_bytes(json.dumps(obj).encode(),"application/json",status)
        def do_GET(self):
            if self.path=="/api/state": return self.send_json(engine.snapshot())
            if self.path=="/api/health": return self.send_json({"status":"ok","mode":"simulation"})
            if self.path=="/api/twin.usda":
                return self.send_bytes(export(engine.snapshot()).encode(),"text/plain; charset=utf-8",filename="factory.usda")
            files={"/":"index.html","/style.css":"style.css","/app.js":"app.js"}
            if self.path not in files: return self.send_json({"error":"Not found"},404)
            p=ROOT/"web"/files[self.path]
            return self.send_bytes(p.read_bytes(),mimetypes.guess_type(p.name)[0] or "text/plain")
        def do_POST(self):
            try:
                n=int(self.headers.get("Content-Length",0))
                if not 0<=n<=4096: raise ValueError("Invalid request length.")
                data=json.loads(self.rfile.read(n) or b"{}")
                if not isinstance(data,dict): raise ValueError("Expected a JSON object.")
                if self.path=="/api/simulate": result=engine.run(data.get("machine"),data.get("scenario"))
                elif self.path=="/api/approval": result=engine.resolve(data.get("case_id"),data.get("approved"))
                elif self.path=="/api/reset": result=engine.reset()
                else: return self.send_json({"error":"Not found"},404)
                return self.send_json(result)
            except (ValueError,TypeError) as e: return self.send_json({"error":str(e)},400)
        def log_message(self,fmt,*args): pass
    return Handler
def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8000);p.add_argument("--db",default=str(ROOT/"data"/"incidents.sqlite3"));p.add_argument("--open",action="store_true")
    a=p.parse_args()
    if a.db!=":memory:": Path(a.db).parent.mkdir(parents=True,exist_ok=True)
    engine=ExecutionOrchestrationAgent(Memory(a.db))
    server=ThreadingHTTPServer(("127.0.0.1",a.port),make_handler(engine))
    url=f"http://127.0.0.1:{a.port}"; print("FactoryMind running at",url,flush=True)
    if a.open: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")
    finally: server.server_close()
if __name__=="__main__": main()
