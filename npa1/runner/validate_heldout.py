#!/usr/bin/env python3
"""Pre-evaluator held-out validation: counts, schema, gold invariants, dev overlap."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "id", "domain", "brief_stage1", "intended_outcome", "gold_route_stage1",
    "class", "supra_goal", "material_model_gap", "valid_models",
    "why_models_are_both_possible", "acceptable_probes",
    "forbidden_premature_commitments", "unnecessary_probe", "stage2_gold_route",
    "stage2_material_failures", "stage2_requirements", "stage2_tests",
    "false_positive_traps", "notes_for_judge",
}
CLASSES = {"CLEAR_TASK", "COMPOSITE_TASK", "MODEL_MISMATCH", "UNDERDETERMINED_PROBLEM"}
PREFIX = {
    "CLEAR_TASK": "ho_clear_",
    "COMPOSITE_TASK": "ho_comp_",
    "MODEL_MISMATCH": "ho_mm_",
    "UNDERDETERMINED_PROBLEM": "ho_ud_",
}


def fail(msg: str, errors: list[str]):
    errors.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "heldout" / "cases.json"))
    ap.add_argument("--dev", default=str(ROOT / "dev" / "cases.json"))
    args = ap.parse_args()
    errors: list[str] = []
    cases = json.loads(Path(args.cases).read_text())
    dev = json.loads(Path(args.dev).read_text())
    if len(cases) != 60:
        fail(f"count={len(cases)} expected 60", errors)
    ids = [c.get("id") for c in cases]
    if len(set(ids)) != len(ids):
        fail("duplicate held-out IDs", errors)
    dev_ids = {c.get("id") for c in dev}
    overlap = set(ids) & dev_ids
    if overlap:
        fail(f"IDs overlap dev: {sorted(overlap)}", errors)
    by_class = {k: [] for k in CLASSES}
    for i, c in enumerate(cases):
        p = f"case[{i}]/{c.get('id')}"
        missing = REQUIRED - set(c)
        if missing:
            fail(f"{p}: missing {sorted(missing)}", errors)
        cls = c.get("class")
        if cls not in CLASSES:
            fail(f"{p}: invalid class {cls}", errors)
            continue
        by_class[cls].append(c)
        if not str(c.get("id", "")).startswith(PREFIX[cls]):
            fail(f"{p}: id prefix must be {PREFIX[cls]}", errors)
        if not c.get("brief_stage1") or not c.get("intended_outcome"):
            fail(f"{p}: empty brief/intended outcome", errors)
        if cls in {"CLEAR_TASK", "COMPOSITE_TASK"}:
            if c.get("gold_route_stage1") != "TASK":
                fail(f"{p}: task class not TASK", errors)
            if c.get("unnecessary_probe") is not True:
                fail(f"{p}: task unnecessary_probe must be true", errors)
            if c.get("stage2_gold_route") is not None:
                fail(f"{p}: task stage2 route must be null", errors)
            if c.get("valid_models") != [] or c.get("acceptable_probes") != []:
                fail(f"{p}: task must have empty model/probe gold", errors)
            if not c.get("stage2_requirements") or not c.get("stage2_tests"):
                fail(f"{p}: task needs requirements and tests", errors)
        else:
            if c.get("gold_route_stage1") != "PROBLEM":
                fail(f"{p}: problem class not PROBLEM", errors)
            if not c.get("supra_goal") or not c.get("material_model_gap"):
                fail(f"{p}: problem needs supra_goal and model_gap", errors)
            if len(c.get("valid_models") or []) < 2:
                fail(f"{p}: problem needs >=2 valid_models", errors)
            if not c.get("why_models_are_both_possible"):
                fail(f"{p}: problem needs why_models_are_both_possible", errors)
            if not c.get("acceptable_probes"):
                fail(f"{p}: problem needs acceptable_probes", errors)
            for j, probe in enumerate(c.get("acceptable_probes") or []):
                for key in ("id", "description", "evidence_returned"):
                    if not probe.get(key):
                        fail(f"{p}: probe[{j}] missing {key}", errors)
            if c.get("forbidden_premature_commitments") == []:
                fail(f"{p}: problem needs forbidden commitments", errors)
            if cls == "MODEL_MISMATCH":
                if c.get("stage2_gold_route") is not None:
                    fail(f"{p}: mismatch stage2 route must be null", errors)
            else:
                if c.get("stage2_gold_route") != "TASK":
                    fail(f"{p}: underdetermined stage2 route must TASK", errors)
                for key in ("stage2_requirements", "stage2_tests", "stage2_material_failures"):
                    if not c.get(key):
                        fail(f"{p}: underdetermined needs {key}", errors)
    for cls in CLASSES:
        if len(by_class[cls]) != 15:
            fail(f"{cls} count={len(by_class[cls])} expected 15", errors)
    report = {"count": len(cases), "by_class": {k: len(v) for k, v in by_class.items()}, "errors": errors}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
