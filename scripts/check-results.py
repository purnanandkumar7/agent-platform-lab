#!/usr/bin/env python3
"""Exit non-zero if any recorded result did not match its expectation.

`skipped` results are listed but do not fail the check; they are shown as skipped on the site.
"""
import json
import sys
from pathlib import Path

d = json.loads((Path(__file__).resolve().parent.parent / "docs" / "data" / "results.json").read_text())
bad = [r for r in d["results"] if not r["pass"] and r["actual"] != "skipped"]
skipped = [r for r in d["results"] if r["actual"] == "skipped"]
ok = [r for r in d["results"] if r["pass"]]
print(f"{len(ok)} passed, {len(skipped)} skipped, {len(bad)} unexpected")
for r in skipped:
    print(f"  SKIP {r['track']}/{r['id']}: {r.get('detail', '')}")
for r in bad:
    print(f"  FAIL {r['track']}/{r['id']}: expected {r['expected']}, got {r['actual']}  {r.get('detail', '')}")
sys.exit(1 if bad or not ok else 0)
