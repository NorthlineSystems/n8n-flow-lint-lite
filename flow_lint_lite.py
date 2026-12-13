#!/usr/bin/env python3
"""Flow Lint Lite for n8n - free, offline structure check for n8n workflow JSON exports.
Northline Systems · Free Sampler License · Pro version: https://payhip.com/b/4ToI9
Python 3.8+, standard library only, read-only.

Lite checks: N01 valid export, N02 broken connections, N03 orphan nodes, N04 no trigger,
N08 expressions pointing at missing nodes, N10 duplicate node names."""
import argparse, json, os, re, sys

VERSION = "1.0.0"
PRO_URL = "https://payhip.com/b/4ToI9"
PRO_CHECKS = "N05 hardcoded credentials, N06 unauthenticated webhooks, N07 HTTP timeout/retry, N09 error workflow, N11 disabled nodes, N12 pinned customer data"
TRIGGER_HINTS = ("trigger", "webhook", "cron", "schedule", "manualtrigger", "start", "formtrigger", "chattrigger")
REF_PATTERNS = [re.compile(r"\$\(\s*['\"]([^'\"]+)['\"]\s*\)"), re.compile(r"\$node\[\s*['\"]([^'\"]+)['\"]\s*\]")]
SEV = {"FAIL": 0, "WARN": 1, "INFO": 2}


def node_kind(n):
    return (n.get("type") or "").split(".")[-1].lower()


def is_trigger(n):
    return any(h in node_kind(n) for h in TRIGGER_HINTS)


def strings(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)
    elif isinstance(obj, str):
        yield obj


def lint(wf):
    f = []

    def add(cid, sev, node, msg, fix):
        item = {"id": cid, "severity": sev, "node": node, "message": msg, "fix": fix}
        if item not in f:
            f.append(item)
    if not isinstance(wf, dict) or not isinstance(wf.get("nodes"), list) or not isinstance(wf.get("connections", {}), dict):
        add("N01", "FAIL", "-", "Not an n8n workflow export (needs 'nodes' list and 'connections' object)", "Export via ... > Download in the n8n editor")
        return f
    nodes, conns = wf["nodes"], wf.get("connections", {})
    names = [n.get("name", "") for n in nodes]
    nameset, seen = set(names), set()
    for nm in names:
        if nm in seen:
            add("N10", "FAIL", nm, "Duplicate node name", "Rename one node; references by name become ambiguous")
        seen.add(nm)
    incoming = set()
    for src, outs in conns.items():
        if src not in nameset:
            add("N02", "FAIL", src, "Connection starts at a node that does not exist", "Remove the stale connection or re-add the node")
        for lanes in (outs or {}).values():
            for lane in lanes or []:
                for c in lane or []:
                    tgt = (c or {}).get("node")
                    if tgt not in nameset:
                        add("N02", "FAIL", src, "Connection points to missing node '" + str(tgt) + "'", "Reconnect to an existing node")
                    else:
                        incoming.add(tgt)
    if not any(is_trigger(n) for n in nodes):
        add("N04", "WARN", "-", "No trigger node: the workflow can only run manually", "Add a Schedule, Webhook or app trigger")
    for n in nodes:
        nm = n.get("name", "")
        if not is_trigger(n) and nm not in incoming and nm not in conns and "stickynote" not in node_kind(n):
            add("N03", "WARN", nm, "Orphan node: no input and no output", "Connect it or delete it")
        for val in strings(n.get("parameters") or {}):
            for rx in REF_PATTERNS:
                for ref in rx.findall(val):
                    if ref not in nameset:
                        add("N08", "FAIL", nm, "Expression references missing node '" + ref + "'", "Fix the node name in the expression")
    f.sort(key=lambda x: (SEV[x["severity"]], x["id"], x["node"]))
    return f


def files_from(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _d, fs in os.walk(p):
                for fn in sorted(fs):
                    if fn.endswith(".json"):
                        yield os.path.join(root, fn)
        else:
            yield p


def main(argv=None):
    ap = argparse.ArgumentParser(description="Free structure check for n8n workflow JSON exports (offline).")
    ap.add_argument("paths", nargs="+", help="workflow .json files or folders")
    ap.add_argument("--fail-on", choices=["FAIL", "WARN", "never"], default="FAIL")
    ap.add_argument("--no-pro-hint", action="store_true")
    a = ap.parse_args(argv)
    worst = 3
    for fp in files_from(a.paths):
        try:
            with open(fp, encoding="utf-8") as fh:
                fnd = lint(json.load(fh))
        except (ValueError, OSError) as e:
            fnd = [{"id": "N01", "severity": "FAIL", "node": "-", "message": "Cannot read JSON: " + str(e)[:80], "fix": "Re-export the workflow"}]
        print("== " + fp)
        for x in fnd:
            worst = min(worst, SEV[x["severity"]])
            print("  " + x["severity"].ljust(4) + " " + x["id"] + "  [" + x["node"] + "] " + x["message"])
            print("        fix: " + x["fix"])
        if not fnd:
            print("  PASS  no structural problems found")
    if not a.no_pro_hint:
        print("\nNot checked by Lite (Flow Lint Pro): " + PRO_CHECKS)
        print("Pro version: " + PRO_URL)
    if a.fail_on == "never":
        return 0
    return 1 if worst <= SEV[a.fail_on] else 0


if __name__ == "__main__":
    sys.exit(main())
