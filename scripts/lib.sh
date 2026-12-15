#!/usr/bin/env bash
# Shared helpers for demo-up / run-platform / run-sandbox.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLUSTER="${CLUSTER:-agent-platform-lab}"
REC="python3 $ROOT/scripts/record.py"

now_ms() { python3 -c 'import time; print(int(time.time()*1000))'; }

# apply base services into namespace $1, optional runtimeClassName $2
deploy_base() {
  local ns="$1" rc="${2:-}" line=""
  [ -n "$rc" ] && line="runtimeClassName: $rc"
  sed -e "s/__NS__/$ns/g" -e "s/__RC__/$line/" "$ROOT/base/manifests/base-services.yaml" | kubectl apply -f -
  kubectl -n "$ns" rollout status deploy/mock-model deploy/mcp-server --timeout=180s
}

# Run a one-shot Job in namespace $1 named $2 running python script from $3 with env URL=$4.
# Prints the pod log; returns 0 if the Job completed, 1 if it failed or timed out.
run_job() {
  local ns="$1" name="$2" script="$3" extra_env="${4:-}"
  kubectl -n "$ns" delete job "$name" --ignore-not-found >/dev/null
  cat <<EOF | kubectl apply -f - >/dev/null
apiVersion: batch/v1
kind: Job
metadata: {name: $name, namespace: $ns}
spec:
  backoffLimit: 0
  activeDeadlineSeconds: 120
  ttlSecondsAfterFinished: 600
  template:
    metadata: {labels: {app: agent-task}}
    spec:
      restartPolicy: Never
      runtimeClassName: sandbox
      automountServiceAccountToken: false
      securityContext: {runAsNonRoot: true, runAsUser: 10001, seccompProfile: {type: RuntimeDefault}}
      containers:
      - name: task
        image: agent-platform-lab/agent:latest
        imagePullPolicy: IfNotPresent
        command: ["python", "-c"]
        args:
        - |
$(echo "$script" | sed 's/^/          /')
        env:
        - {name: MODEL_BASE_URL, value: "http://mock-model:8000/v1/chat/completions"}
        - {name: MCP_URL, value: "http://mcp-server:8000/mcp"}
$(echo "$extra_env" | sed '/^$/d; s/^/        /')
        resources:
          requests: {cpu: 50m, memory: 64Mi}
          limits: {cpu: 500m, memory: 256Mi}
        securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: ["ALL"]}}
EOF
  local i
  for i in $(seq 1 90); do
    if kubectl -n "$ns" wait --for=condition=complete "job/$name" --timeout=1s >/dev/null 2>&1; then
      kubectl -n "$ns" logs "job/$name" 2>&1; return 0
    fi
    if kubectl -n "$ns" wait --for=condition=failed "job/$name" --timeout=1s >/dev/null 2>&1; then
      kubectl -n "$ns" logs "job/$name" 2>&1; return 1
    fi
  done
  kubectl -n "$ns" describe pod -l job-name="$name" 2>&1 | tail -20
  return 1
}

PROBE_PY='import os, urllib.request, urllib.error
try:
    urllib.request.urlopen(os.environ["URL"], timeout=5)
    print("REACHED")
except urllib.error.HTTPError:
    print("REACHED")
except Exception as e:
    print("BLOCKED", type(e).__name__)'

annotate() { echo "::notice title=$1::$2"; }
