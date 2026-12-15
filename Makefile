.PHONY: demo-up demo-run demo-run-sandbox demo-run-platform check demo-down

demo-up:            ## kind cluster + Calico + Kyverno + images (GVISOR=1 to install gVisor)
	bash scripts/demo-up

demo-run-platform:
	bash scripts/run-platform

demo-run-sandbox:
	bash scripts/run-sandbox

demo-run: demo-run-platform demo-run-sandbox check

check:              ## fail if any recorded result is not as expected
	python3 scripts/check-results.py

demo-down:
	kind delete cluster --name agent-platform-lab
