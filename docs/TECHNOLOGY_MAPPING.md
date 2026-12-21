# NVIDIA technology mapping and integration plan

The challenge requests understanding of seven NVIDIA/OpenUSD technologies; it does not require all seven to be installed. The default demo runs locally, without paid services or GPU hardware. All actions target a simulation.

| Technology | Role in production | Current prototype | Next integration step |
|---|---|---|---|
| NVIDIA NIM | Serve model inference behind an HTTP interface | Optional OpenAI-compatible chat request adapter in `factorymind/agents.py`; mocked response and connection-failure tests pass. No live NVIDIA endpoint was used. | Deploy a supported Nemotron NIM, set model and /v1 base URL; validate latency, response quality and failure handling. |
| NVIDIA NeMo | Workflow development, evaluation and observability | Custom typed Python coordinator and 17 local unit/API tests; NeMo not installed. | Instrument event envelopes and replay cases against evaluation criteria; evaluate current NeMo governance/evaluation tooling. |
| NVIDIA Nemotron | Reasoning about anomaly evidence and SOP context | Optional NIM advisory rationale; deterministic policy retains control. No live model test. | Choose a supported Nemotron model from the running NIM's model listing; compare its grounded rationale against a human-labeled case suite. |
| NVIDIA embedding models | Semantic maintenance retrieval / RAG | Implemented keyword retrieval of synthetic SOP excerpts, plus generated rule rationale; no vector embeddings or LLM-based RAG in offline mode. | Embed approved manuals with a supported NeMo Retriever Embedding NIM; store vectors and metadata, retrieve top-k passages, pass cited context to Nemotron. |
| NVIDIA Omniverse | Industrial 3D digital twin visualization and collaboration | Browser canvas 3D preview synchronized to backend state; standalone USD export. Native Omniverse not run. | Open exported stage in USD-compatible Omniverse tooling; subscribe to state updates and update prim properties and material/display color. |
| OpenUSD | Scene interchange and machine-state attributes | Generated ASCII USD stage (USDA) with stable machine prim paths, geometry, temperature, vibration, RPM and status metadata. Text export verified; native USD parser not available in this environment. | Validate stage in usdview / Omniverse; use an API such as pxr.Usd to update a persistent stage. |
| NVIDIA Isaac Sim (optional) | Robot and sensor simulation | Synthetic readings only; no physics model. | Replace the simulator with Isaac Sim sensor adapters and synchronize state via USD or a message bus. |

## Architecture safeguards

- NIM output is untrusted advisory text. It cannot select actions, change state, bypass approval, or call machines.
- Critical actions are restricted to the explicit simulation-only pause and require the matching incident ID plus a Boolean approval.
- The demo binds to loopback; there is no physical actuator, authentication system or production authorization workflow.
- Use role-based authorization, authenticated messaging, hardware safety interlocks, signed audit events and validated control adapters before industrial deployment.
- The temperature, vibration and speed limits are synthetic and illustrative, not real equipment standards.

## Native digital twin milestone

1. Download `/api/twin.usda` with the machine in NORMAL, CRITICAL and PAUSED states.
2. Open a snapshot in a USD-capable tool. Each machine is at `/Factory/M_01`, `/Factory/M_02`, or `/Factory/M_03`.
3. Inspect custom `factory:status`, `factory:temperature`, `factory:vibration`, `factory:rpm` attributes and `StatusBeacon` child.
4. In a future USD/Omniverse integration, subscribe to `sensor.batch`, `approval.requested` and `action.executed`; update corresponding prim metadata and display color on each state change. The prototype exports on demand, not a native Omniverse live stream.

## Primary documentation

- [NVIDIA NIM for LLMs - Nemotron and OpenAI-compatible API](https://docs.nvidia.com/nim/large-language-models/2.0.10/get-started/advanced/get-started-nemotron-3.5-lightning)
- [NeMo Agent Toolkit evaluation](https://docs.nvidia.com/nemo/agent-toolkit/latest/improve-workflows/evaluate.html)
- [NeMo Agent Toolkit overview and migration guidance](https://docs.nvidia.com/nemo/agent-toolkit/latest/index.html) (the documentation flags toolkit deprecation; select maintained successor components for new deployments).
- [NVIDIA NeMo Retriever Embedding NIM overview](https://docs.nvidia.com/nim/nemo-retriever/embedding/latest/overview.html)
- [NVIDIA Omniverse OpenUSD overview](https://docs.omniverse.nvidia.com/usd/)
- [NVIDIA virtual factory OpenUSD guide](https://docs.omniverse.nvidia.com/vfi/latest/guide/open-usd.html)
- [Isaac Sim documentation](https://docs.isaacsim.omniverse.nvidia.com/)
