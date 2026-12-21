import json, os, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from unittest.mock import patch
from factorymind.agents import Reading, MonitoringAgent, PredictiveAgent, NIMAdvisor
from factorymind.engine import Memory, ExecutionOrchestrationAgent
from factorymind.usd import export
from run import make_handler
from http.server import ThreadingHTTPServer

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.memory=Memory(":memory:"); self.e=ExecutionOrchestrationAgent(self.memory)
    def tearDown(self): self.memory.conn.close()
    def run_case(self,scenario="overheat",machine="M-01"): return self.e.run(machine,scenario)["case"]
    def test_normal(self):
        c=self.run_case("normal")
        self.assertEqual(c["monitoring"]["severity"],"normal")
        self.assertEqual(c["decision"]["action"],"CONTINUE_MONITORING")
        self.assertEqual(c["status"],"COMPLETED")
    def test_overheat(self):
        c=self.run_case()
        self.assertEqual(c["monitoring"]["severity"],"critical")
        self.assertEqual(c["prediction"]["risk"],"high")
        self.assertEqual(c["decision"]["action"],"PAUSE_SIMULATED_MACHINE")
        self.assertEqual(c["status"],"PENDING_APPROVAL")
        self.assertEqual(self.e.states["M-01"],"CRITICAL")
        self.assertIn("SOP-01",c["decision"]["source_ids"])
    def test_vibration(self):
        c=self.run_case("vibration","M-02")
        self.assertEqual(c["monitoring"]["anomalies"][0]["metric"],"vibration")
        self.assertIn("SOP-02",c["decision"]["source_ids"])
    def test_warning(self):
        for machine in ("M-01","M-02","M-03"):
            c=self.run_case("warning",machine)
            self.assertEqual(c["decision"]["action"],"CREATE_INSPECTION_TICKET")
            self.assertEqual(c["status"],"COMPLETED")
    def test_combined(self):
        c=self.run_case("combined")
        self.assertEqual(len(c["monitoring"]["anomalies"]),3)
        self.assertIn("SOP-03",c["decision"]["source_ids"])
    def test_approval(self):
        c=self.run_case()
        s=self.e.resolve(c["id"],True)
        self.assertEqual(s["case"]["status"],"EXECUTED")
        self.assertEqual(s["machines"][0]["state"],"PAUSED")
        self.assertIn("action.executed",[t["type"] for t in s["case"]["trace"]])
        with self.assertRaises(ValueError): self.e.resolve(c["id"],True)
    def test_rejection(self):
        c=self.run_case(); s=self.e.resolve(c["id"],False)
        self.assertEqual(s["case"]["status"],"REJECTED")
        self.assertEqual(s["machines"][0]["state"],"CRITICAL")
    def test_gate(self):
        c=self.run_case()
        for wrong in ("unknown",None):
            with self.assertRaises(ValueError): self.e.resolve(wrong,True)
        with self.assertRaises(ValueError): self.e.resolve(c["id"],"true")
        with self.assertRaises(ValueError): self.e.run("M-02","normal")
    def test_reset_cancel(self):
        c=self.run_case(); s=self.e.reset()
        self.assertIsNone(s["case"]); self.assertEqual(s["memory"][0]["status"],"CANCELLED")
        self.assertTrue(all(m["state"]=="NORMAL" for m in s["machines"]))
    def test_memory(self):
        c=self.run_case(); self.e.resolve(c["id"],False)
        n=self.run_case("normal")
        self.assertEqual(n["decision"]["prior_incidents"],1)
    def test_trace(self):
        c=self.run_case()
        self.assertEqual([t["sequence"] for t in c["trace"]],[1,2,3,4,5])
        self.assertEqual(c["trace"][2]["payload"],c["prediction"])
    def test_forecast(self):
        h=[Reading("M-01",i,65+3*i,2,1200) for i in range(5)]
        m=MonitoringAgent().run(h[-1]); p=PredictiveAgent().run(h[-1],h,m)
        self.assertEqual(p["forecasts"][0]["slope"],3)
        self.assertEqual(p["forecasts"][0]["minutes_to_critical"],4.3)
        self.assertEqual(p["risk"],"high")
    def test_export(self):
        c=self.run_case(); self.e.resolve(c["id"],True)
        usd=export(self.e.snapshot())
        self.assertTrue(usd.startswith("#usda 1.0"))
        self.assertIn('custom string factory:status = "PAUSED"',usd)
        self.assertIn('def Xform "M_02"',usd)
    def test_persist_across_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"incidents.sqlite"; a=Memory(path); e=ExecutionOrchestrationAgent(a)
            c=e.run("M-02","overheat")["case"]; e.resolve(c["id"],False); a.conn.close()
            b=Memory(path); e2=ExecutionOrchestrationAgent(b)
            self.assertEqual(e2.snapshot()["memory"][0]["status"],"REJECTED")
            b.conn.close()
    def test_nim_fallback(self):
        with patch.dict(os.environ,{"NIM_BASE_URL":"http://localhost:1/v1","NIM_MODEL":"test"}):
            a=NIMAdvisor().advise({},{},"CONTINUE_MONITORING")
            self.assertEqual(a["mode"],"fallback")
    def test_nim_mock(self):
        from unittest.mock import MagicMock
        res=MagicMock();res.__enter__.return_value.read.return_value='{"choices":[{"message":{"content":"Advisory only"}}]}'
        with patch.dict(os.environ,{"NIM_BASE_URL":"http://local/v1","NIM_MODEL":"test","NIM_API_KEY":"secret"}),patch("urllib.request.urlopen",return_value=res) as client:
            a=NIMAdvisor().advise({},{},"CONTINUE_MONITORING")
            self.assertEqual(a["mode"],"nim");self.assertEqual(a["text"],"Advisory only")
            self.assertEqual(client.call_args.args[0].full_url,"http://local/v1/chat/completions")

class APITests(unittest.TestCase):
    def test_end_to_end_api(self):
        mem=Memory(":memory:"); e=ExecutionOrchestrationAgent(mem)
        server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(e))
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        url=f"http://127.0.0.1:{server.server_port}"
        def req(path,data=None):
            request=urllib.request.Request(url+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(request) as res: return res.read()
        try:
            self.assertEqual(json.loads(req("/api/health"))["status"],"ok")
            self.assertIn(b"Smart factory control room",req("/"))
            result=json.loads(req("/api/simulate",{"machine":"M-02","scenario":"overheat"}))
            case_id=result["case"]["id"]
            with self.assertRaises(urllib.error.HTTPError): req("/api/approval",{"case_id":"bad","approved":True})
            result=json.loads(req("/api/approval",{"case_id":case_id,"approved":True}))
            self.assertEqual(result["machines"][1]["state"],"PAUSED")
            self.assertIn(b'factory:status = "PAUSED"',req("/api/twin.usda"))
            result=json.loads(req("/api/reset",{})); self.assertIsNone(result["case"])
        finally:
            server.shutdown();server.server_close();mem.conn.close()
if __name__=="__main__": unittest.main()
