# Submission notes

Status is derived from `docs/data/results.json`, which the scripts write. Nothing here is marked done unless a run recorded it.

## Links
- Repo: https://github.com/purnanandkumar7/agent-platform-lab
- Site: https://purnanandkumar7.github.io/agent-platform-lab/
- Video: https://youtu.be/XMYs0Qe-9Fk

## Abstracts
`abstract-sandbox.md` and `abstract-platform.md`. Both are vendor-neutral and under 1000 characters (876 and 857 for the body text).

Claims that depend on a successful run, so check the Results tab before submitting:
- **Sandbox:** "pod start time and memory with and without gVisor". Only true if the `startup-ms-*` and `memory-mb-*` rows show `measured`, not `skipped`. If gVisor cannot be installed in CI, run `GVISOR=1 make demo-up demo-run` locally and say "recorded locally".
- **Sandbox:** "audience-bound and short-lived tokens". The expiry check (`token-expired`) only runs with `SLOW=1`; otherwise it shows `skipped`.
- **Platform:** "one agent run is one trace". Backed by the `one-trace-per-run` row.
- **Platform:** no manual-versus-scripted timing has been taken, and the abstract does not claim one.

## What is deliberately not in the repo
- GitOps (Argo CD / Flux), a vector database, a real model server. None are deployed; none are claimed.
- Kata Containers: discussed in the talk only.

## Known limits
- CI uses a mock model so the agent -> MCP path can be tested without a GPU. It is not an LLM.
- gVisor start-time and memory numbers compare two runtimes on one node. They are indicative, not a benchmark.
- `docs/assets/demo.mp4` is a separate recording (GitOps with an agent orchestrator). It is labelled as such on the site and is not produced by this repo.

## Security
Revoke any GitHub token that was pasted into a chat: https://github.com/settings/tokens
