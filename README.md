# FactoryMind — Agentic AI Smart Factory

An offline-first, simulation-only industrial multi-agent orchestration prototype for the internship technical challenge. Four specialized agents collaborate through structured messages, predict abnormal operating trends, select a maintenance recommendation and coordinate a human-approved simulated response.

## Quick start (Windows / macOS / Linux)

**Requirements:** Python 3.10+ and a modern web browser. No Python packages, Node, API keys, internet access or dedicated GPU required.

1. Extract the ZIP and open a terminal inside the `FactoryMind` folder.
2. Run:

   ```powershell
   python run.py --open
   ```

   On Windows, use `py run.py --open` if `python` is not recognized.
3. If the browser does not open, visit **http://127.0.0.1:8000**.
4. Select **M-02 Robot assembly** and **Thermal overload**, click **Run agent workflow**.
5. Inspect the red status beacon, sensor graph, messages, SOP references and pending approval. Approve the simulated pause; see the blue beacon and EXECUTED audit record.
6. Click **Export OpenUSD** to download a current `.usda` snapshot.
7. Reset the simulation to restore equipment state. Incident history persists in SQLite.

Stop the server with Ctrl+C. If port 8000 is in use: `python run.py --port 8001 --open`.

## Architecture

![System architecture](docs/architecture.png)

![Event workflow](docs/workflow.png)

### Agent responsibilities and collaboration

| Agent | Receives | Outputs |
|---|---|---|
| Monitoring | Five simulated sensor readings / latest reading | Severity, affected metrics, threshold evidence |
| Predictive intelligence | Monitoring result and latest five samples | Least-squares trend, estimated time to threshold, heuristic risk, SOP excerpts |
| Decision-making | Risk, anomaly data, SOP IDs, prior incident count | Action enum, rationale, human-approval requirement, optional NIM advice |
| Execution & orchestration | All structured outputs and supervisor decision | Ordered message trace, approval gate, simulated state update, persistent audit and USD export |

The coordinator is a deterministic event-driven state machine rather than an open-ended LLM agent loop. An event records producer, consumer, event type, sequence, timestamp, payload and summary. Modules are separable; they run in one local Python process. The optional NIM adapter provides model-generated explanation but cannot authorize or execute actions.

### Example workflow

Thermal overload on M-02 generates five readings ending at 94°C. The Monitoring agent detects the critical 90°C threshold; Predictive intelligence calculates the recent trend and retrieves SOP-01; Decision selects `PAUSE_SIMULATED_MACHINE`; Orchestration creates `PENDING_APPROVAL`. No pause is performed until approval; rejection retains the critical status. Approval changes only the simulated state to PAUSED. The dashboard and exported USD scene reflect that state.

### Scenario coverage

| Scenario | Expected decision |
|---|---|
| Normal operation | Continue monitoring |
| Cooling warning (steady high temperature) | Record inspection ticket; no machine control |
| Thermal overload | Request supervisor-approved pause |
| Bearing vibration | Request supervisor-approved pause |
| Combined fault | Request supervisor-approved pause |

For a clean comparison, reset between scenarios; active incidents cannot be overwritten while approval is pending. All readings and limits are synthetic. The predictor uses linear least-squares extrapolation, not a trained failure classifier or calibrated probability. The local knowledge base contains demo SOPs, not manufacturer documentation.

## NVIDIA technologies / production roadmap

See [Technology mapping](docs/TECHNOLOGY_MAPPING.md) for the required seven technologies, current implementation status, references and the native digital twin integration path.

Optional NIM advisory invocation:

```powershell
$env:NIM_BASE_URL="http://localhost:8001/v1"
$env:NIM_MODEL="<served-model-id>"
# Only if the endpoint requires an API key:
# $env:NIM_API_KEY="..."
python run.py --open
```

Use the actual model ID listed by your own NIM service. Linux/macOS use `export NIM_BASE_URL=...` and `export NIM_MODEL=...`. This adapter was tested using a mock and an unavailable endpoint. Hosting a NIM can require a GPU, access and fees; default mode does not use it. Network errors fall back to the deterministic policy. Never commit keys.

## API

| Method and path | Request / response |
|---|---|
| GET /api/health | Health status |
| GET /api/state | Machines, readings, workflow, audit memory |
| POST /api/simulate | `{"machine":"M-02","scenario":"overheat"}` |
| POST /api/approval | `{"case_id":"<active id>","approved":true}` |
| POST /api/reset | `{}` |
| GET /api/twin.usda | USD scene file |

All endpoints are local. One workflow can await approval at a time; duplicate or mismatched approvals are rejected. Reset cancels a pending action. Persistent audit stores incidents, but simulated equipment state resets on process restart.

## Tests

```bash
python -m unittest discover -s tests -v
```

17 tests cover normal/warning/critical scenarios, predictive trend math, multi-agent trace, memory persistence, approval and rejection, replay protection, reset, USD generation, optional NIM mock/fallback, and direct HTTP end-to-end execution.

## Project structure

```
FactoryMind/
  run.py                  # Local HTTP JSON API and static UI
  factorymind/
    agents.py             # Monitoring, predictive, decision, NIM advisor
    engine.py             # Coordinator, simulator, approval and memory
    usd.py                # OpenUSD stage generation
  web/                    # HTML, CSS, native JavaScript/canvas dashboard
  docs/                   # Diagrams, NVIDIA mapping, demo walkthrough
  tests/                  # Unit and API integration tests
  data/                   # Runtime local SQLite (created automatically)
```

## Limitations and production next steps

- No native Omniverse/Isaac Sim runtime or live hardware coupling. The web preview is a custom projected 3D visualization, not Omniverse.
- The standalone USD exporter generates text; native parser/scene viewer validation was not available in the build environment.
- The optional NIM integration is an HTTP adapter, not a deployed model. NeMo, embeddings and Isaac Sim are proposed. The offline path is rule-based and uses keyword SOP retrieval, not semantic/vector RAG.
- Single local process, one active case and synthetic data. A production system needs persistent workflow recovery, event streaming, authenticated roles, immutable audit logs, plant-specific thresholds, real sensor validation and real-world safety certification.
- No physical controls are connected; this is a demonstration, not a certified safety system.

## Submission

See [demo guide](docs/DEMO_GUIDE.md) for the recommended 2–3 minute recording. Create a repository under your GitHub account, push the extracted source, and provide the repository and demonstration video links in the submission email. Do not upload runtime SQLite files or credentials.

The companion narrated API walkthrough (provided separately) uses captured HTTP execution results. See `docs/example_demo_trace.json`, `docs/example_factory_paused.usda` and `docs/TEST_RESULTS.txt`. The build environment could not reach the local server through its separate browser, so the browser rendering requires a local visual check before submission; the actual HTTP workflow and JavaScript syntax were verified.


## Public demo deployment

[Deploy to Render](https://render.com/deploy?repo=https%3A%2F%2Fgithub.com%2Fchandu-4e4%2FFactoryMind-AI)

The repository contains a free-tier `render.yaml` configuration and `hosted.py` entry point. The public demo runs the same agents and dashboard as the local app. It uses an in-memory SQLite database for synthetic incidents, so hosted history resets when the service restarts. Public visitors share one simulation instance. No physical machines are connected.
