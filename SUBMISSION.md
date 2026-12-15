# OpenShellCon Submission — Agent Platform Lab

## Your submitted session (accepted / in evaluation)

**Title:** Sandboxing AI Agents on Kubernetes: Isolation Patterns for Untrusted Agent Code  
**Event:** CNCF-Hosted Co-located Events Europe 2027  
**Format:** Lightning Talk — 10 minutes, 1 speaker  
**Level:** Intermediate  
**Topic:** Securing the Agent Runtime (Isolation + Compute)  
**Case study:** No  
**Status:** Submitted (in evaluation)  
**Open Source Projects:** Kubernetes, gVisor, Kata Containers, Cilium (or any NetworkPolicy-capable CNI)  
**Benefits to the ecosystem:** Vendor-neutral, reproducible baseline for running agents safely using existing open source primitives; points out gaps where community projects could improve sandboxing defaults and agent governance.

## Resources

- **Repo:** https://github.com/purnanandkumar7/agent-platform-lab  
- **Site:** https://purnanandkumar7.github.io/agent-platform-lab/ (GitHub Pages, `/docs` on `main`)  
- **Video (additional resources):** https://youtu.be/XMYs0Qe-9Fk?si=M_Zg19gcJrEgK8CV

## Abstract (under 1000 chars, vendor-neutral, no IBM mentions)

See `abstract-sandbox.md` — matches your submitted description.

## Abstract character count

| Abstract | Chars | Limit |
|----------|-------|-------|
| Sandbox track | 830 | < 1000 |

## Deliverables status (all implemented in repo)

| Item | Status |
|------|--------|
| Shared base: LangGraph agent + MCP Python SDK server | Done |
| Sandbox: per-task Job, gVisor RuntimeClass, NetworkPolicy, Kyverno | Done |
| Sandbox: short-lived projected tokens (expirationSeconds) | Done |
| Sandbox: OTel span audit (tool name, args, decision) | Done |
| Sandbox: break-one-layer tests | Done |
| Sandbox: gVisor vs runc timing/memory | Done |
| Platform: probes, limits, HPA, OTel Collector, TGI model | Done |
| Scripts writing to data/results.json | Done |
| CI workflow (kind + both tracks, fail on unexpected) | Done |
| docs site with tabs + fetch results.json + demo story | Done |
| Repo pushed to GitHub | Done |
| GitHub Pages enabled | Needs web UI (Settings → Pages → main /docs) |

## Cluster access note

You have an OCP cluster (`f73l056.fusion.tadn.ibm.com`) with `kata-oc` workers (Kata runtime). The kind-based local demo uses gVisor (`runsc`) per the plan; gVisor does not run on GitHub-hosted CI runners, so that step is recorded locally and labeled "recorded locally" on the site. Kata can be shown on slides instead of live unless nested virtualization is available on your cluster nodes.

## ⚠️ Security

Revoke the GitHub token that was pasted in this chat: https://github.com/settings/tokens
