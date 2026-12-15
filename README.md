# Agent Platform Lab

One repo, shared base, two demo tracks for OpenShellCon:

- **`base/`** — LangGraph agent + MCP Python SDK tool server + Dockerfiles (shared)
- **`track-platform/`** — "Hours to Minutes": probes, limits, HPA, OpenTelemetry Collector, TGI model serving
- **`track-sandbox/`** — "Sandboxing": per-task Jobs, gVisor RuntimeClass, default-deny NetworkPolicy, Kyverno guardrails
- **`scripts/`** — `demo-up`, `run-platform`, `run-sandbox`
- **`data/results.json`** — real results from both tracks
- **`docs/`** — github.io site (tabs per track, fetches `data/results.json`)

## Repo layout

```
agent-platform-lab/
├── base/             # agent, MCP tool server, Dockerfile (shared)
├── track-platform/   # "Hours to Minutes": serving, autoscaling, tracing, GitOps
├── track-sandbox/    # "Sandboxing": runtime isolation, egress, creds, admission
├── scripts/          # demo-up, run-platform, run-sandbox
├── data/results.json # real results from both tracks
├── docs/             # github.io site (two tabs)
└── .github/workflows/e2e.yml
```

## Quick start

```bash
# 1. Create kind cluster and deploy base services
bash scripts/demo-up

# 2. Run platform track
bash scripts/run-platform

# 3. Run sandbox track
bash scripts/run-sandbox
```

## License

Apache-2.0 — see [LICENSE](LICENSE).
