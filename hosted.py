"""Public demonstration entry point for Render. Local run.py stays unchanged."""
import os
from http.server import ThreadingHTTPServer
from factorymind.engine import ExecutionOrchestrationAgent, Memory
from run import make_handler

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    # Demo-only data is isolated from the user's laptop and resets on restart.
    engine = ExecutionOrchestrationAgent(Memory(":memory:"))
    with ThreadingHTTPServer(("0.0.0.0", port), make_handler(engine)) as server:
        print(f"FactoryMind public simulation listening on port {port}", flush=True)
        server.serve_forever()
