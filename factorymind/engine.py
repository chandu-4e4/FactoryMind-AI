"""Coordinator, explicit message envelopes, incident memory, and approval gate."""
import json, sqlite3, threading, uuid
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path
from .agents import Reading, MonitoringAgent, PredictiveAgent, DecisionAgent

MACHINES = [
    {"id":"M-01","name":"CNC milling","line":"LINE A","base":(58,1.8,1200),"pos":(-5,0,-2)},
    {"id":"M-02","name":"Robot assembly","line":"LINE A","base":(62,2.2,1320),"pos":(0,0,-2)},
    {"id":"M-03","name":"Quality inspection","line":"LINE B","base":(54,1.4,1100),"pos":(5,0,-2)},
]
SCENARIOS = {"normal":"Normal operation","overheat":"Thermal overload","vibration":"Bearing vibration","warning":"Cooling warning","combined":"Combined fault"}

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
class Memory:
    def __init__(self, path):
        self.conn=sqlite3.connect(path,check_same_thread=False)
        self.conn.row_factory=sqlite3.Row
        self.conn.execute("CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, machine TEXT, scenario TEXT, severity TEXT, status TEXT, action TEXT, created TEXT, evidence TEXT)")
        self.conn.commit()
    def count(self,machine):
        return self.conn.execute("SELECT count(*) FROM incidents WHERE machine=? AND severity!='normal'",(machine,)).fetchone()[0]
    def save(self,case):
        self.conn.execute("INSERT OR REPLACE INTO incidents VALUES(?,?,?,?,?,?,?,?)",
            (case["id"],case["machine"],case["scenario"],case["monitoring"]["severity"],case["status"],case["decision"]["action"],case["created"],json.dumps(case)))
        self.conn.commit()
    def latest(self):
        return [dict(r) for r in self.conn.execute("SELECT id,machine,scenario,severity,status,action,created FROM incidents ORDER BY rowid DESC LIMIT 15")]
class ExecutionOrchestrationAgent:
    name="Execution & orchestration"
    def __init__(self, memory):
        self.memory=memory
        self.monitor=MonitoringAgent(); self.predict=PredictiveAgent(); self.decide=DecisionAgent()
        self.lock=threading.RLock(); self.reset()
    def reset(self):
        with self.lock:
            if getattr(self,"case",None) and self.case["status"]=="PENDING_APPROVAL":
                self.case["status"]="CANCELLED"; self.memory.save(self.case)
            self.minute=0; self.case=None; self.histories={}; self.states={}
            for m in MACHINES:
                temp,vib,rpm=m["base"]
                self.histories[m["id"]]=[Reading(m["id"],i,temp+(i%3-1)*.3,round(vib+(i%3-1)*.1,2),rpm+(i%3-1)*10) for i in range(-5,1)]
                self.states[m["id"]]="NORMAL"
            return self.snapshot()
    def _event(self,trace, sender, receiver, kind, payload,summary):
        trace.append({"sequence":len(trace)+1,"time":now(),"sender":sender,"receiver":receiver,
                      "type":kind,"payload":payload,"summary":summary})
    def run(self,machine,scenario):
        with self.lock:
            if machine not in self.histories or scenario not in SCENARIOS: raise ValueError("Unknown machine or scenario.")
            if self.case and self.case["status"]=="PENDING_APPROVAL": raise ValueError("Resolve the pending approval before starting another scenario.")
            if self.states[machine]=="PAUSED": raise ValueError("Machine paused. Reset simulation to resume.")
            base=next(m["base"] for m in MACHINES if m["id"]==machine)
            finals={"normal":base,"warning":(80,2.4,1320),"overheat":(94,3.1,1420),"vibration":(67,8.2,1420),"combined":(96,8.4,1900)}
            target=finals[scenario]; start=self.histories[machine][-1]; trace=[]
            # Five simulated minutes let forecasting use a real trend rather than one snapshot.
            for step in range(1,6):
                self.minute+=1
                f=1 if scenario=="warning" else step/5
                reading=Reading(machine,self.minute,round(start.temperature+(target[0]-start.temperature)*f,1),
                    round(start.vibration+(target[1]-start.vibration)*f,2),round(start.rpm+(target[2]-start.rpm)*f))
                self.histories[machine].append(reading)
            self.histories[machine]=self.histories[machine][-30:]
            self._event(trace,"Simulator","Monitoring","sensor.batch",{"latest":asdict(reading),"samples":5},"5 simulated sensor samples delivered.")
            mon=self.monitor.run(reading)
            self._event(trace,"Monitoring","Predictive intelligence","monitoring.result",mon,mon["summary"])
            pred=self.predict.run(reading,self.histories[machine],mon)
            self._event(trace,"Predictive intelligence","Decision-making","prediction.result",pred,pred["summary"])
            dec=self.decide.run(mon,pred,self.memory.count(machine))
            self._event(trace,"Decision-making",self.name,"decision.proposal",dec,dec["summary"])
            state="PENDING_APPROVAL" if dec["requires_approval"] else "COMPLETED"
            self.states[machine]="CRITICAL" if mon["severity"]=="critical" or pred["risk"]=="high" else mon["severity"].upper()
            if dec["requires_approval"]:
                self._event(trace,self.name,"Human supervisor","approval.requested",{"action":dec["action"]},"Critical action blocked until supervisor approval.")
            else:
                self._event(trace,self.name,"Dashboard","workflow.completed",{"action":dec["action"]},"Inspection ticket recorded." if dec["action"]=="CREATE_INSPECTION_TICKET" else "Normal operation; monitoring continues.")
            self.case={"id":uuid.uuid4().hex[:12],"machine":machine,"scenario":scenario,"created":now(),"reading":asdict(reading),
                       "monitoring":mon,"prediction":pred,"decision":dec,"status":state,"trace":trace}
            self.memory.save(self.case)
            return self.snapshot()
    def resolve(self, case_id, approved):
        with self.lock:
            c=self.case
            if not c or c["id"]!=case_id or c["status"]!="PENDING_APPROVAL": raise ValueError("No matching pending approval.")
            if type(approved) is not bool: raise ValueError("Approval must be a boolean.")
            if approved:
                self.states[c["machine"]]="PAUSED"
                c["status"]="EXECUTED"
                self._event(c["trace"],"Human supervisor",self.name,"approval.granted",{},"Supervisor approved the simulated pause.")
                self._event(c["trace"],self.name,"Digital twin","action.executed",{"machine":c["machine"],"state":"PAUSED"},"Simulated machine paused; no physical equipment connected.")
            else:
                c["status"]="REJECTED"
                self._event(c["trace"],"Human supervisor",self.name,"approval.rejected",{},"Supervisor rejected the action; critical machine remains flagged.")
            self.memory.save(c)
            return self.snapshot()
    def snapshot(self):
        with self.lock:
            return {"minute":self.minute,"machines":[{"id":m["id"],"name":m["name"],"line":m["line"],"state":self.states[m["id"]],
                "reading":asdict(self.histories[m["id"]][-1]),"history":[asdict(r) for r in self.histories[m["id"]][-18:]],"pos":m["pos"]} for m in MACHINES],
                "case":self.case,"memory":self.memory.latest(),"scenarios":SCENARIOS,"mode":"SIMULATION"}
