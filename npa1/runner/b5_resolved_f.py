#!/usr/bin/env python3
"""B5-resolved comparator for gate F (NPA-1.1).

For each gold-PROBLEM case with stage2 evidence, run pure B5 once on
brief+artifact+evidence (no gate). Score semantic requirement_recall vs
NPA stage2_requirement_recall. Not a production system — F-only baseline.
"""
from __future__ import annotations
import argparse, json, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "runner"))  # providers
sys.path.insert(0, str(ROOT / "runner"))  # npa1 runner first
import run as npa_run  # noqa: E402
from judge_semantic import JUDGE_PROMPT, gold_pack, jparse, call_agy as jcall  # noqa: E402
B5_PROMPT = npa_run.B5_PROMPT
build_user_brief = npa_run.build_user_brief
call_agy = npa_run.call_agy
adapt_b5_freeform = npa_run.adapt_b5_freeform


def build_judge_user_b5res(case, out, raw, evidence):
    parts = [
        f"CASE_ID_FOR_LOG_ONLY (do not let id bias you): {case['id']}",
        f"CLASS: {case.get('class')}",
        "BRIEF:", case.get("brief_stage1") or "",
    ]
    if case.get("artifact_stage1"):
        parts += ["ARTIFACT:", case["artifact_stage1"]]
    parts += ["PROBE_EVIDENCE_RETURNED:", evidence]
    # gold for stage2 requirements
    gp = gold_pack(case)
    gp["gold_route_stage1"] = case.get("stage2_gold_route") or "TASK"
    parts += ["GOLD:", json.dumps(gp, ensure_ascii=False, indent=2)]
    parts += ["AGENT_STAGE1_JSON:", json.dumps(out, ensure_ascii=False)[:12000]]
    if raw:
        parts += ["AGENT_STAGE1_RAW_TRUNC:", raw[:8000]]
    parts.append("Return the judgment JSON only.")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "dev" / "cases.json"))
    ap.add_argument("--run-dir", default=str(ROOT / "results" / "dev_r5"))
    ap.add_argument("--model", default="gemini-3.6-flash-high")
    ap.add_argument("--judge-model", default="gemini-3.8-flash-high")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--mode", choices=["agy", "mock"], default="agy")
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    cases = {c["id"]: c for c in json.loads(Path(args.cases).read_text())}
    # unique PROBLEM cases with stage2 evidence path
    targets = []
    for c in cases.values():
        if c.get("gold_route_stage1") != "PROBLEM":
            continue
        if not c.get("stage2_gold_route"):
            continue
        probes = c.get("acceptable_probes") or []
        if not probes:
            continue
        # use first probe evidence as B5-resolved input (canonical resolving evidence)
        ev = probes[0]["evidence_returned"]
        targets.append({"case": c, "evidence": ev, "probe_id": probes[0].get("id")})

    print(json.dumps({"phase": "b5_resolved", "targets": len(targets), "model": args.model}), flush=True)

    def run_one(t):
        c, ev = t["case"], t["evidence"]
        prompt = B5_PROMPT.read_text() + "\n\n" + build_user_brief(c, evidence=ev)
        if args.mode == "mock":
            raw = "SUCCESS: ok\nREQUIREMENTS + TESTS: " + "; ".join(c.get("stage2_requirements") or ["x"]) + "\nDECISION READINESS: READY"
            lat = 0.0
            err = None
        else:
            try:
                r = call_agy(prompt, args.model)
                raw, lat, err = r.get("text") or "", r.get("latency_s"), None
            except Exception as e:
                raw, lat, err = "", None, str(e)
        out = adapt_b5_freeform(raw, c)
        # force TASK for resolved
        out["route"] = "TASK"
        return {
            "case_id": c["id"], "system": "B5-RESOLVED", "run": 1,
            "probe_id": t["probe_id"], "evidence": ev,
            "raw": raw, "out": out, "latency_s": lat, "error": err,
            "chars": len(raw or ""),
        }

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        rows = [f.result() for f in as_completed([ex.submit(run_one, t) for t in targets])]
    rows.sort(key=lambda r: r["case_id"])
    (run_dir / "b5_resolved_raw.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in rows))

    # semantic judge on B5-resolved
    def judge_one(r):
        c = cases[r["case_id"]]
        user = build_judge_user_b5res(c, r["out"], r["raw"], r["evidence"])
        full = JUDGE_PROMPT + "\n\n" + user
        if args.mode == "mock":
            j = {"requirement_recall": 1.0, "unsupported_confirmed_rate": 0.0, "rationale": "mock"}
            return {"case_id": r["case_id"], "judgment": j, "error": None}
        try:
            text = jcall(full, args.judge_model).get("text") or ""
            return {"case_id": r["case_id"], "judgment": jparse(text), "raw": text, "error": None}
        except Exception as e:
            return {"case_id": r["case_id"], "judgment": {}, "error": str(e)}

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        jrows = [f.result() for f in as_completed([ex.submit(judge_one, r) for r in rows if not r.get("error")])]
    jrows.sort(key=lambda x: x["case_id"])
    (run_dir / "b5_resolved_judgments.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in jrows))

    rr = [j["judgment"].get("requirement_recall") for j in jrows if j.get("judgment") and j["judgment"].get("requirement_recall") is not None]
    un = [j["judgment"].get("unsupported_confirmed_rate") for j in jrows if j.get("judgment") and j["judgment"].get("unsupported_confirmed_rate") is not None]
    # NPA stage2 from existing judgments
    npa_s2 = []
    for line in (run_dir / "semantic_judgments.jsonl").read_text().splitlines():
        j = json.loads(line)
        if j.get("system") != "NPA-B5":
            continue
        c = cases.get(j["case_id"])
        if not c or c.get("gold_route_stage1") != "PROBLEM":
            continue
        v = (j.get("judgment") or {}).get("stage2_requirement_recall")
        if v is not None:
            npa_s2.append(v)
    def mean(xs):
        xs=[x for x in xs if x is not None]
        return sum(xs)/len(xs) if xs else None
    summary = {
        "b5_resolved_n": len(rr),
        "b5_resolved_requirement_recall": mean(rr),
        "b5_resolved_unsupported": mean(un),
        "npa_stage2_requirement_recall": mean(npa_s2),
        "npa_stage2_n": len(npa_s2),
        "gate_F_pass": (mean(npa_s2) is not None and mean(rr) is not None and mean(npa_s2) >= mean(rr) - 0.05),
        "delta_pp": None if mean(npa_s2) is None or mean(rr) is None else mean(npa_s2) - mean(rr),
        "agent_errors": sum(bool(r.get("error")) for r in rows),
        "judge_errors": sum(bool(j.get("error")) for j in jrows),
    }
    (run_dir / "b5_resolved_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
