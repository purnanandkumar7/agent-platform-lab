# Agent Platform Lab

A small agent, an MCP tool server, and two tracks that run on a local `kind` cluster:

- **Platform track**: deploy the agent with probes, limits, an HPA and an OpenTelemetry collector; check the live cluster.
- **Sandbox track**: run each task as its own Job pod and try to break out of every layer (egress, admission, credentials, runtime). Each attempt's outcome is recorded.

Results are written by the scripts to `docs/data/results.json` and rendered on the site. Checks that could not run are recorded as `skipped`, not as passes.

## Layout

```
base/             agent (LangGraph), MCP server (official Python SDK), mock model, shared manifests
track-platform/   manifests: agent Deployment, HPA, OTel collector
track-sandbox/    manifests: namespace + egress policy, Kyverno rules; tests/: one bypass pod per rule
scripts/          demo-up, run-platform, run-sandbox, measure-runtime, record.py, check-results.py
docs/             GitHub Pages site (served from /docs on main); docs/data/results.json
```

## Run it

Requires Docker, kind, kubectl.

```bash
make demo-up            # kind + Calico + Kyverno + images.  GVISOR=1 make demo-up  also installs gVisor
make demo-run           # both tracks, then fails if any result is unexpected
SLOW=1 make demo-run-sandbox   # also waits ~11 min to prove a token stops working after expiry
```

## What the model is

`MODEL_BASE_URL` points at any OpenAI-compatible chat endpoint. CI uses `base/mock_model`, a deterministic stub that requests the `echo` tool once, so the agent -> MCP -> audit path is tested without a GPU. It is not an LLM. Point `MODEL_BASE_URL` at TGI, vLLM or Ollama for real inference.

## CI

`.github/workflows/e2e.yml` builds the cluster, tries to install gVisor, runs both tracks and fails on any unexpected result. If gVisor cannot be installed on the runner, the sandbox runtime falls back to runc and the runtime-cost rows are recorded as `skipped`; the results file says which runtime was used.

## License

Apache-2.0, see [LICENSE](LICENSE).
