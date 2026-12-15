#!/usr/bin/env python3
"""Append real measurements / test outcomes to docs/data/results.json.

Usage:
  record.py reset <track>
  record.py meta  key=value [key=value ...]
  record.py add   track=sandbox id=egress-blocked name="..." layer=networkpolicy \
                  expected=deny actual=deny [detail="..."] [value=123 unit=ms]

`pass` is computed (expected == actual), never supplied by the caller.
actual=skipped marks a check that could not run; it is shown, never counted as a pass.
"""
import json
import os
import sys
import time
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "docs" / "data" / "results.json"


def load():
    if PATH.exists():
        return json.loads(PATH.read_text())
    return {"meta": {}, "results": []}


def save(d):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(d, indent=2) + "\n")


def kv(args):
    out = {}
    for a in args:
        k, _, v = a.partition("=")
        out[k] = v
    return out


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    d = load()
    if cmd == "reset":
        d["results"] = [r for r in d["results"] if r["track"] != args[0]]
    elif cmd == "meta":
        d["meta"].update(kv(args))
        d["meta"] = {k: v for k, v in d["meta"].items() if v != ""}  # empty value clears a key
    elif cmd == "add":
        r = kv(args)
        for k in ("value",):
            if k in r:
                r[k] = float(r[k]) if r[k] not in ("", "null") else None
        r["pass"] = r.get("expected") == r.get("actual")
        r["recorded"] = os.environ.get("RECORDED_BY", "local")
        r["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        d["results"] = [x for x in d["results"] if not (x["track"] == r["track"] and x["id"] == r["id"])]
        d["results"].append(r)
        flag = "PASS" if r["pass"] else ("SKIP" if r.get("actual") == "skipped" else "FAIL")
        print(f"[result] {flag} {r['track']}/{r['id']} expected={r.get('expected')} actual={r.get('actual')} {r.get('detail', '')}")
    else:
        sys.exit(f"unknown command {cmd}")
    save(d)


if __name__ == "__main__":
    main()
