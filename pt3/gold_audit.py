#!/usr/bin/env python3
"""Audit whether NPA-1 held-out TASK gold requirements are entailed by the brief.
  python3 pt3/gold_audit.py --model gemini-4-neon-medium --runs 3 --out pt3/results/gold_audit_v1
Majority label over runs per requirement; the lead hand-checks every non-ENTAILED majority.
"""
import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PT3 = Path(__file__).resolve().parent
REPO = PT3.parent
sys.path.insert(0, str(REPO / "runner"))
PROMPT = (PT3 / "prompts" / "gold_audit.md").read_text()


def jparse(t):
    import re
    m = re.search(r"\{.*\}", t or "", re.S)
    try:
        return json.loads(m.group()) if m else {}
    except Exception:
        return {}


def one(case, run, model, mode):
    reqs = case.get("stage2_requirements") or []
    if mode == "mock":
        return {"case_id": case["id"], "run": run, "items": [{"requirement": r, "label": "ENTAILED", "why": "mock"} for r in reqs], "error": None}
    from providers import call_agy
    body = f"{PROMPT}\n\nBRIEF:\n{case['brief_stage1']}\nARTIFACT:\n{case.get('artifact_stage1') or '-'}\nGOLD:\n" + json.dumps(reqs, ensure_ascii=False)
    try:
        j = jparse(call_agy(body, model=model, timeout="360s")["text"])
        return {"case_id": case["id"], "run": run, "items": j.get("items") or [], "error": None if j else "unparsed"}
    except Exception as e:
        return {"case_id": case["id"], "run": run, "items": [], "error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(REPO / "npa1" / "heldout" / "cases.json"))
    ap.add_argument("--classes", default="CLEAR_TASK,COMPOSITE_TASK")
    ap.add_argument("--model", default="gemini-4-neon-medium")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--mode", choices=["agy", "mock"], default="agy")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cases = [c for c in json.loads(Path(a.cases).read_text()) if c.get("class") in set(a.classes.split(","))]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        res = [f.result() for f in as_completed([ex.submit(one, c, r, a.model, a.mode) for c in cases for r in range(1, a.runs + 1)])]
    res.sort(key=lambda x: (x["case_id"], x["run"]))
    (out / "raw.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in res))
    by = {c["id"]: c for c in cases}
    rows, tally = [], Counter()
    for cid, c in by.items():
        for i, req in enumerate(c.get("stage2_requirements") or []):
            labels = []
            for x in res:
                if x["case_id"] == cid and len(x["items"]) > i:
                    labels.append(str(x["items"][i].get("label", "")).upper())
            maj = Counter(labels).most_common(1)[0][0] if labels else "MISSING"
            tally[(c["class"], maj)] += 1
            rows.append(f"| {c['class']} | {cid} | {req} | {maj} | {dict(Counter(labels))} |")
    md = ["| class | case | gold requirement | majority | votes |", "|---|---|---|---|---|"] + rows
    md += ["", "Totals: " + json.dumps({f"{k[0]}:{k[1]}": v for k, v in sorted(tally.items())})]
    (out / "REPORT.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[-1:]), json.dumps({"errors": sum(bool(x["error"]) for x in res)}))


if __name__ == "__main__":
    main()
