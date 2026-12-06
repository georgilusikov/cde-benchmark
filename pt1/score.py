#!/usr/bin/env python3
"""PT-1 scorer: per-system means, paired case-bootstrap deltas, frozen gates.
  python3 pt1/score.py --run-dir pt1/results/heldout_task_v1
"""
from __future__ import annotations

import argparse
import json
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

# Frozen in PREREGISTRATION.md before any agy call. Do not edit after results.
# BENEFIT: at least one must pass. HARM: every one must pass.
BENEFIT = {
    "falsifiable_rate": ("min_delta", 0.15),
    "control_rate": ("min_delta", 0.30),
    "gold_test_recall": ("min_delta", 0.05),
}
GATES = {
    "requirement_recall": ("min_delta", -0.02),
    "gold_test_recall": ("min_delta", -0.02),
    "unsupported_confirmed_rate": ("max_delta", 0.01),
    "unsupported_test_rate": ("max_delta", 0.02),
    "chars_ratio": ("max_ratio", 1.6),
    "latency_ratio": ("max_ratio", 1.6),
}
METRICS = ["requirement_recall", "unsupported_confirmed_rate", "readiness_correct",
           "falsifiable_rate", "control_rate", "gold_test_recall", "unsupported_test_rate", "chars", "latency_s"]


def load(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def per_row(d: Path) -> dict:
    rows = {(r["case_id"], r["system"], r["run"]): {"chars": r.get("stage1_chars"), "latency_s": r.get("stage1_latency_s"),
                                                   "error": r.get("stage1_error")} for r in load(d / "raw_outputs.jsonl")}
    for j in load(d / "semantic_judgments.jsonl"):
        k = (j["case_id"], j["system"], j["run"])
        if k in rows and not j.get("error"):
            g = j.get("judgment") or {}
            for m in ("requirement_recall", "unsupported_confirmed_rate", "readiness_correct"):
                rows[k][m] = g.get(m)
    for j in load(d / "test_judgments.jsonl"):
        k = (j["case_id"], j["system"], j["run"])
        g = j.get("judgment") or {}
        if k not in rows or j.get("error") or not g:
            continue
        n = g.get("agent_test_count") or 0
        rows[k]["falsifiable_rate"] = (g.get("falsifiable_count") or 0) / n if n else 0.0
        rows[k]["control_rate"] = g.get("control_present")
        rows[k]["gold_test_recall"] = g.get("gold_test_recall")
        rows[k]["unsupported_test_rate"] = (g.get("unsupported_test_count") or 0) / n if n else 0.0
    return rows


def case_means(rows: dict, system: str, metric: str) -> dict:
    by = defaultdict(list)
    for (c, s, _), v in rows.items():
        if s == system and isinstance(v.get(metric), (int, float)):
            by[c].append(float(v[metric]))
    return {c: st.mean(x) for c, x in by.items()}


def boot(a: dict, b: dict, n: int = 2000, seed: int = 7) -> tuple:
    cs = sorted(set(a) & set(b))
    if not cs:
        return None, None, None
    d = [b[c] - a[c] for c in cs]
    rng = random.Random(seed)
    sims = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(n))
    return st.mean(d), sims[int(0.025 * n)], sims[int(0.975 * n)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--baseline", default="B5")
    ap.add_argument("--candidates", default="PT,PTT")
    a = ap.parse_args()
    d = Path(a.run_dir)
    rows = per_row(d)
    systems = sorted({k[1] for k in rows})
    summary = {}
    for s in systems:
        summary[s] = {"n_rows": sum(1 for k in rows if k[1] == s),
                      "errors": sum(1 for k, v in rows.items() if k[1] == s and v.get("error"))}
        for m in METRICS:
            cm = case_means(rows, s, m)
            if m == "latency_s":
                vals = [v[m] for k, v in rows.items() if k[1] == s and isinstance(v.get(m), (int, float))]
                summary[s][m] = st.median(vals) if vals else None
            else:
                summary[s][m] = st.mean(cm.values()) if cm else None
    def check(base: str, cand: str, table: dict) -> dict:
        res = {}
        for m, (kind, thr) in table.items():
            if kind == "max_ratio":
                src = "chars" if m == "chars_ratio" else "latency_s"
                bv, cv = summary[base][src], summary[cand][src]
                val = cv / bv if bv else None
                ok = val is not None and val <= thr
                res[m] = {"value": val, "threshold": thr, "pass": ok}
                continue
            mean_d, lo, hi = boot(case_means(rows, base, m), case_means(rows, cand, m))
            ok = mean_d is not None and (mean_d >= thr if kind == "min_delta" else mean_d <= thr)
            res[m] = {"delta": mean_d, "ci95": [lo, hi], "threshold": thr, "kind": kind, "pass": ok}
        return res

    gates = {}
    base = a.baseline
    for cand in [c for c in a.candidates.split(",") if c in summary]:
        ben, harm = check(base, cand, BENEFIT), check(base, cand, GATES)
        gates[cand] = {"benefit": ben, "harm": harm,
                       "ALL_PASS": any(v["pass"] for v in ben.values()) and all(v["pass"] for v in harm.values())}
    # Attribution of the terms block: PTT must beat PT on recall (+0.02) or unsupported (-0.01) with no harm.
    if "PT" in summary and "PTT" in summary:
        att = check("PT", "PTT", {"requirement_recall": ("min_delta", 0.02), "unsupported_confirmed_rate": ("max_delta", -0.01)})
        harm = check("PT", "PTT", GATES)
        gates["PTT_over_PT"] = {"benefit": att, "harm": harm,
                                "ALL_PASS": any(v["pass"] for v in att.values()) and all(v["pass"] for v in harm.values())}
    out = {"summary": summary, "gates": gates}
    (d / "score.json").write_text(json.dumps(out, indent=2))
    lines = ["| system | " + " | ".join(METRICS) + " |", "|---|" + "---:|" * len(METRICS)]
    for s in systems:
        lines.append(f"| {s} | " + " | ".join("-" if summary[s][m] is None else f"{summary[s][m]:.3f}" for m in METRICS) + " |")
    lines.append("")
    for cand, res in gates.items():
        lines.append(f"### {cand}: {'PASS' if res['ALL_PASS'] else 'FAIL'}")
        for part in ("benefit", "harm"):
            for m, v in res[part].items():
                lines.append(f"- {part} {m}: {json.dumps(v)}")
    (d / "REPORT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
