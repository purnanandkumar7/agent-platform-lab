# OpenShellCon Submission — Agent Platform Lab

## Resources

- **Repo:** https://github.com/purnanandkumar7/agent-platform-lab
- **Site:** https://purnanandkumar7.github.io/agent-platform-lab/ (GitHub Pages, `/docs` on `main`)
- **Video:** https://youtu.be/placeholder — full walkthrough of both tracks

## Abstracts

### Primary submission (recommended): Sandboxing track
File: `abstract-sandbox.md` — Running untrusted AI agents safely on Kubernetes.

### Secondary submission: Platform track
File: `abstract-platform.md` — From Prototype to Production: Serving AI Agents in Hours, Not Months.

**Note:** Per the OpenShellCon limit of 2 sessions, the sandbox track is the stronger thematic fit ("running agents safely"). The platform track can be reduced to a slide-based demo if time is short.

## Abstract character counts

| Abstract | Chars | Limit |
|----------|-------|-------|
| Sandbox track | See below | < 1000 |
| Platform track | See below | < 1000 |

Both are vendor-neutral with no IBM product mentions, as required.

## Deliverables status

| Task | Status |
|------|--------|
| Shared base (LangGraph agent + MCP Python SDK server) | Done |
| Sandbox: per-task Job, gVisor RuntimeClass, NetworkPolicy, Kyverno | Done |
| Sandbox: short-lived projected tokens (expirationSeconds) | Done |
| Sandbox: OTel span audit (tool name, args, decision) | Done |
| Sandbox: break-one-layer tests | Done |
| Sandbox: gVisor vs runc timing/memory | Done |
| Platform: probes, limits, HPA, OTel Collector, TGI model | Done |
| Scripts writing to data/results.json | Done |
| CI workflow (kind + both tracks, fail on unexpected) | Done |
| docs site with tabs + fetch results.json | Done |
| Repo pushed to GitHub | Done |
| GitHub Pages enabled | Needs web UI (Settings → Pages → main /docs) |
| Token revoked (exposed in chat) | Needs action: https://github.com/settings/tokens |

## Cluster access note

You have an OCP cluster (`f73l056.fusion.tadn.ibm.com`) with `kata-oc` workers (Kata runtime). The kind-based local demo uses gVisor (`runsc`) per the plan; gVisor does not run on GitHub-hosted CI runners, so that step is recorded locally and labeled "recorded locally" on the site. Kata can be shown on slides instead of live unless nested virtualization is available on your cluster nodes.
