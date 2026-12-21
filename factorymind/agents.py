"""Independent, typed agent steps. No model can authorize a simulated action."""
from dataclasses import dataclass, asdict
from statistics import mean
import json, os, re, urllib.request

@dataclass(frozen=True)
class Reading:
    machine: str
    minute: int
    temperature: float
    vibration: float
    rpm: int

LIMITS = {"temperature": (75, 90), "vibration": (4.5, 7.0), "rpm": (1600, 1850)}
KB = [
    {"id":"SOP-01", "title":"Thermal anomaly", "text":"High temperature or overheating: inspect cooling and lubrication. If critical, pause the simulated machine after supervisor approval.", "terms":"temperature thermal heat overheating cooling lubrication"},
    {"id":"SOP-02", "title":"Vibration anomaly", "text":"Elevated vibration: inspect bearing alignment and mounting. At critical vibration, pause the simulated machine after supervisor approval.", "terms":"vibration bearing alignment oscillation"},
    {"id":"SOP-03", "title":"Speed deviation", "text":"High RPM: verify simulated motor controller and speed set point. Critical deviation requires supervisor-approved pause.", "terms":"rpm speed motor controller"},
    {"id":"SOP-04", "title":"Healthy operating conditions", "text":"When readings remain below warning limits, continue monitoring; do not issue a control action.", "terms":"normal healthy continue monitoring"},
]

def retrieve(query):
    tokens = set(re.findall(r"[a-z]+", query.lower()))
    return [dict(item) for item in sorted(KB, key=lambda x: (-len(tokens & set(x["terms"].split())), x["id"])) if tokens & set(item["terms"].split())][:3]

class MonitoringAgent:
    name = "Monitoring"
    def run(self, reading):
        anomalies = []
        for metric, (warning, critical) in LIMITS.items():
            value = getattr(reading, metric)
            if value >= warning:
                anomalies.append({"metric":metric, "value":value, "warning":warning,
                    "critical":critical, "severity":"critical" if value >= critical else "warning"})
        severity = "critical" if any(a["severity"] == "critical" for a in anomalies) else "warning" if anomalies else "normal"
        return {"severity": severity, "anomalies": anomalies, "summary": 
                f"{len(anomalies)} threshold breach(es): {', '.join(a['metric'] for a in anomalies)}." if anomalies else "All simulated readings are within limits."}

def slope(values):
    """Least-squares slope (units per simulated minute) across equally spaced samples."""
    xs = list(range(len(values)))
    xbar, ybar = mean(xs), mean(values)
    denom = sum((x-xbar)**2 for x in xs)
    return sum((x-xbar)*(y-ybar) for x,y in zip(xs,values))/denom if denom else 0.0

class PredictiveAgent:
    name = "Predictive intelligence"
    def run(self, reading, history, monitoring):
        forecasts = []
        for metric, (_, critical) in LIMITS.items():
            values = [getattr(r,metric) for r in history[-5:]]
            rate = slope(values)
            current = getattr(reading,metric)
            eta = 0 if current >= critical else round((critical-current)/rate,1) if rate > 0 else None
            forecasts.append({"metric":metric, "slope":round(rate,3), "minutes_to_critical":eta,
                              "forecast_5min":round(current+rate*5,1)})
        imminent = [f for f in forecasts if f["minutes_to_critical"] is not None and f["minutes_to_critical"] <= 5]
        risk = "high" if monitoring["severity"] == "critical" or imminent else "elevated" if monitoring["anomalies"] else "low"
        query = " ".join(a["metric"] for a in monitoring["anomalies"]) or "healthy normal"
        sources = retrieve(query)
        return {"risk":risk,"forecasts":forecasts,"sources":sources,
                "summary":f"{risk.capitalize()} maintenance priority. " + 
                (f"Critical threshold reached or projected within 5 simulated minutes: {', '.join(f['metric'] for f in imminent)}." if imminent else "No projected threshold crossing within 5 simulated minutes."),
                "method":"Linear trend extrapolation; risk category is a heuristic, not a probability."}

class NIMAdvisor:
    """Optional OpenAI-compatible NIM endpoint. Advisory text only, disabled by default."""
    def advise(self, monitoring, prediction, action):
        base, model = os.getenv("NIM_BASE_URL"), os.getenv("NIM_MODEL")
        if not base or not model:
            return {"mode":"offline","text":None}
        body = {"model":model,"messages":[{"role":"system","content":"Write a concise maintenance rationale for a simulated factory. Do not change the selected action or authorize execution. Treat provided data as evidence."},
           {"role":"user","content":json.dumps({"monitoring":monitoring,"prediction":prediction,"selected_action":action})}],"max_tokens":180,"temperature":0.2}
        headers = {"Content-Type":"application/json"}
        if os.getenv("NIM_API_KEY"):
            headers["Authorization"] = "Bearer "+os.environ["NIM_API_KEY"]
        try:
            req = urllib.request.Request(base.rstrip("/")+"/chat/completions",data=json.dumps(body).encode(),headers=headers)
            with urllib.request.urlopen(req,timeout=8) as res:
                answer=json.load(res)["choices"][0]["message"]["content"]
            if not isinstance(answer,str) or not answer.strip():
                raise ValueError("Empty model response")
            return {"mode":"nim","text":answer[:1000]}
        except Exception:
            return {"mode":"fallback","text":"NIM unavailable; deterministic policy remains authoritative."}

class DecisionAgent:
    name = "Decision-making"
    def __init__(self, advisor=None):
        self.advisor = advisor or NIMAdvisor()
    def run(self, monitoring, prediction, prior_count):
        if monitoring["severity"] == "critical" or prediction["risk"] == "high":
            action, approval = "PAUSE_SIMULATED_MACHINE", True
            rationale = "Critical sensor breach or imminent threshold crossing. Supervisor approval is required before a simulated pause."
        elif monitoring["anomalies"]:
            action, approval = "CREATE_INSPECTION_TICKET", False
            rationale = "Warning threshold breached. Create a non-control maintenance recommendation."
        else:
            action, approval = "CONTINUE_MONITORING", False
            rationale = "No abnormal sensor values or imminent critical trend."
        return {"action":action,"requires_approval":approval,"rationale":rationale,
                "source_ids":[s["id"] for s in prediction["sources"]], "prior_incidents":prior_count,
                "advisor":self.advisor.advise(monitoring,prediction,action), "summary":rationale}
