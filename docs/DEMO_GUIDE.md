# 2–3 minute live demonstration guide

Start the server with `python run.py --open`. Record the dashboard and narrate in your own words.

| Time | On-screen action | Suggested narration |
|---|---|---|
| 0:00–0:25 | Show dashboard and green normal machines | “FactoryMind is a simulation-only smart factory prototype. It connects four specialized agents through structured events and includes sensor monitoring, predictive maintenance, policy decisions and approval-controlled execution.” |
| 0:25–0:50 | Choose M-02 and Thermal overload, then Run agent workflow | “Five synthetic sensor samples are generated. Monitoring detects the critical temperature threshold. Predictive intelligence extrapolates the recent trend, classifies maintenance priority and retrieves a relevant SOP.” |
| 0:50–1:15 | Scroll to Agent collaboration and open a message payload | “Each message records its producer, consumer, event type and evidence. The decision agent proposes a simulated pause; the coordinator blocks the action while approval is pending.” |
| 1:15–1:40 | Approve the simulated pause, show state change, scroll to incident memory | “After supervisor approval, the machine state changes to PAUSED. The trace and SQLite audit record capture the outcome. Repeated or mismatched approvals are rejected.” |
| 1:40–2:05 | Export OpenUSD snapshot; show `factory:status` and beacon | “The stage contains reusable machine geometry and custom sensor and state attributes. The browser visualization is a lightweight preview; native Omniverse integration would subscribe to state updates on these same prims.” |
| 2:05–2:30 | Show technology mapping and test command | “NVIDIA NIM and Nemotron can add advisory reasoning via the optional adapter. NeMo can support evaluation and NVIDIA embeddings can enable semantic SOP retrieval. The offline version does not need a GPU, and the 17 automated tests validate the core workflow.” |

## Windows recording

Open the dashboard in a browser, keep the server running, and record using Windows Game Bar (Win+Alt+R where supported), Snipping Tool screen recorder, or OBS Studio. Check the microphone before recording. Save the video as MP4, upload it to Google Drive or another accessible video platform, and make the link available to the reviewer. Verify the link in an incognito window.

## Key talking points

- The system is a **functional offline prototype**, not a deployed NVIDIA industrial stack.
- The four agents collaborate through an explicit coordinator and event payloads.
- Explain the regression estimate and why it is not a failure probability.
- Explain why a model cannot act without trusted business policy and human approval.
- Clearly identify what is implemented and what is proposed. Do not claim live native Omniverse or NIM inference.

## Included companion walkthrough

A separate FactoryMind_Demo.mp4 is a 2-minute 36-second narrated walkthrough constructed from the actual local HTTP execution and test results. It is not a live browser screen capture; you can use it as a technical overview or record the browser workflow in your own voice using the plan above. Captured data is in example_demo_trace.json and the exported scene is example_factory_paused.usda.
