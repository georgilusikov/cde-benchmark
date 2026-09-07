#!/usr/bin/env python3
import json, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path("/Users/georgilusikov/.openclaw/workspace/cde-benchmark/npa1")
sys.path.insert(0, str(ROOT.parent / "runner"))
sys.path.insert(0, str(ROOT / "runner"))
from judge_semantic import JUDGE_PROMPT, gold_pack, jparse, call_agy as jcall  # noqa: E402

run_dir = ROOT / "results" / "dev_r5"
cases = {c["id"]: c for c in json.loads((ROOT / "dev" / "cases.json").read_text())}
raw = [json.loads(l) for l in (run_dir / "b5_resolved_raw.jsonl").read_text().splitlines()]
jud = [json.loads(l) for l in (run_dir / "b5_resolved_judgments.jsonl").read_text().splitlines()]
byj = {j["case_id"]: j for j in jud}
byr = {r["case_id"]: r for r in raw}


def build_judge_user_b5res(case, out, rawt, evidence):
    parts = [
        f"CASE_ID_FOR_LOG_ONLY (do not let id bias you): {case['id']}",
        f"CLASS: {case.get('class')}",
        "BRIEF:",
        case.get("brief_stage1") or "",
    ]
    if case.get("artifact_stage1"):
        parts += ["ARTIFACT:", case["artifact_stage1"]]
    parts += ["PROBE_EVIDENCE_RETURNED:", evidence]
    gp = gold_pack(case)
    gp["gold_route_stage1"] = case.get("stage2_gold_route") or "TASK"
    parts += ["GOLD:", json.dumps(gp, ensure_ascii=False, indent=2)]
    parts += ["AGENT_STAGE1_JSON:", json.dumps(out, ensure_ascii=False)[:12000]]
    if rawt:
        parts += ["AGENT_STAGE1_RAW_TRUNC:", rawt[:8000]]
    parts.append("Return the judgment JSON only.")
    return "\n".join(parts)


need = []
for j in jud:
    rr = (j.get("judgment") or {}).get("requirement_recall")
    if rr is None or j.get("error"):
        need.append(j["case_id"])
print(json.dumps({"retry": need}), flush=True)


def one(cid):
    r = byr[cid]
    c = cases[cid]
    user = build_judge_user_b5res(c, r["out"], r["raw"], r["evidence"])
    full = JUDGE_PROMPT + "\n\n" + user
    try:
        text = jcall(full, "gemini-3.8-flash-high").get("text") or ""
        return {"case_id": cid, "judgment": jparse(text), "raw": text, "error": None}
    except Exception as e:
        return {"case_id": cid, "judgment": {}, "error": str(e), "raw": ""}


with ThreadPoolExecutor(max_workers=5) as ex:
    news = [f.result() for f in as_completed([ex.submit(one, c) for c in need])]
for n in news:
    byj[n["case_id"]] = n
    print(
        json.dumps(
            {
                "case_id": n["case_id"],
                "rr": (n.get("judgment") or {}).get("requirement_recall"),
                "err": n.get("error"),
            }
        ),
        flush=True,
    )
out = sorted(byj.values(), key=lambda x: x["case_id"])
(run_dir / "b5_resolved_judgments.jsonl").write_text(
    "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out)
)
rr = [
    j["judgment"].get("requirement_recall")
    for j in out
    if (j.get("judgment") or {}).get("requirement_recall") is not None
]
un = [
    j["judgment"].get("unsupported_confirmed_rate")
    for j in out
    if (j.get("judgment") or {}).get("unsupported_confirmed_rate") is not None
]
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
    return sum(xs) / len(xs) if xs else None


summary = {
    "b5_resolved_n": len(rr),
    "b5_resolved_requirement_recall": mean(rr),
    "b5_resolved_unsupported": mean(un),
    "npa_stage2_requirement_recall": mean(npa_s2),
    "npa_stage2_n": len(npa_s2),
    "gate_F_pass": mean(npa_s2) is not None
    and mean(rr) is not None
    and mean(npa_s2) >= mean(rr) - 0.05,
    "delta_pp": None
    if mean(npa_s2) is None or mean(rr) is None
    else mean(npa_s2) - mean(rr),
    "judge_errors": sum(bool(j.get("error")) for j in out),
    "missing_rr": [
        j["case_id"]
        for j in out
        if (j.get("judgment") or {}).get("requirement_recall") is None
    ],
}
(run_dir / "b5_resolved_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2), flush=True)
