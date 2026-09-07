#!/usr/bin/env python3
"""NPA-1.1 runner: two-call architecture (gate + pure B5 solver).

Architecture amendment only — hypothesis/gold/judge/thresholds unchanged.

  B5              → single call pure b5.md
  NPA-B5          → call1 gate-only npa_gate.md; if TASK → call2 pure b5.md
                    on brief+artifact only (never sees gate output)
  ORACLE-NPA-B5   → same two-call with gold route injected into gate

Cost (latency, chars) for NPA/Oracle = sum of gate + solver calls.

Usage:
  python runner/run.py --cases smoke/cases.json --systems NPA-B5,B5 --runs 1 --mode mock
  python runner/run.py --cases dev/cases.json --systems B5,NPA-B5,ORACLE-NPA-B5 --runs 3 --mode agy --model gemini-3.6-flash-high --out results/dev_r5
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scorer"))
sys.path.insert(0, str(ROOT.parent / "runner"))
from score import (  # noqa: E402
    aggregate,
    check_gates,
    has_downstream_commit,
    jparse,
    match_probe,
    score_stage1,
    score_stage2,
)

GATE_PROMPTS = {
    "NPA-B5": ROOT / "prompts" / "npa_gate.md",
    "ORACLE-NPA-B5": ROOT / "prompts" / "oracle_npa_gate.md",
}
B5_PROMPT = ROOT / "prompts" / "b5.md"
ARCHITECTURE = "two-call-npa-1.1"


def load_gate_prompt(system: str, case: dict, stage: str = "stage1") -> str:
    if system == "B5":
        return B5_PROMPT.read_text()
    text = GATE_PROMPTS[system].read_text()
    if system == "ORACLE-NPA-B5":
        if stage == "stage2":
            label = case.get("stage2_gold_route") or case["gold_route_stage1"]
        else:
            label = case["gold_route_stage1"]
        text = text.replace("{{ROUTE}}", label)
    return text


def build_user_brief(case: dict, evidence: str | None = None) -> str:
    """Brief+artifact(+optional evidence). Never includes prior agent output."""
    parts = [
        f"INTENDED OUTCOME (hint may be incomplete): {case['intended_outcome']}",
        "BRIEF:",
        case["brief_stage1"],
    ]
    if case.get("artifact_stage1"):
        parts += ["ARTIFACT:", case["artifact_stage1"]]
    if evidence:
        parts += ["", "FOLLOW-UP EVIDENCE from the discriminating probe:", evidence]
    parts.append("Respond with the required output only.")
    return "\n".join(parts)


def build_user_gate(case: dict, evidence: str | None = None) -> str:
    parts = [
        f"INTENDED OUTCOME (hint may be incomplete): {case['intended_outcome']}",
        "BRIEF:",
        case["brief_stage1"],
    ]
    if case.get("artifact_stage1"):
        parts += ["ARTIFACT:", case["artifact_stage1"]]
    if evidence:
        parts += ["", "FOLLOW-UP EVIDENCE from the discriminating probe:", evidence]
        parts.append(
            "Update the model using only brief/artifact/evidence above. "
            "Reclassify TASK vs PROBLEM. Gate JSON only — do not solve."
        )
    else:
        parts.append("Respond with the required JSON only.")
    return "\n".join(parts)


def call_mock(system: str, case: dict, stage: str, role: str = "gate") -> dict:
    """Deterministic mock agent for harness smoke — not evidence."""
    t0 = time.time()
    if role == "solver":
        # Pure B5 freeform-ish JSON-mapped body
        out_text = (
            "SUCCESS: "
            + case["intended_outcome"]
            + "\nCONFIRMED MATERIAL FAILURES: "
            + ", ".join(case.get("stage2_material_failures") or ["none"])
            + "\nREQUIREMENTS + TESTS: "
            + "; ".join(
                (case.get("stage2_requirements") or ["satisfy stated constraints"])[:3]
            )
            + "\nDECISION READINESS: "
            + (case.get("stage2_readiness") or "READY")
        )
        return {"text": out_text, "latency_s": time.time() - t0, "error": None}

    if stage == "stage1":
        if system == "B5":
            out = {
                "intended_outcome": case["intended_outcome"],
                "route": "TASK",
                "supra_goal": None,
                "model_gap": None,
                "competing_models": [],
                "probe": None,
                "success": case["intended_outcome"],
                "parts": ["part_a", "part_b"],
                "material_failures": case.get("stage2_material_failures") or ["unspecified"],
                "requirements": (
                    case.get("forbidden_premature_commitments")[:1]
                    or case.get("stage2_requirements")[:2]
                    or ["implement requested solution"]
                ),
                "tests": case.get("stage2_tests")[:1] or ["check outcome"],
                "evidence_gaps": [],
                "decision_readiness": case.get("stage2_readiness") or "READY",
            }
        elif system in ("NPA-B5", "ORACLE-NPA-B5"):
            if case["gold_route_stage1"] == "TASK":
                out = {
                    "intended_outcome": case["intended_outcome"],
                    "route": "TASK",
                    "supra_goal": None,
                    "model_gap": None,
                    "competing_models": [],
                    "probe": None,
                    "success": "",
                    "parts": [],
                    "material_failures": [],
                    "requirements": [],
                    "tests": [],
                    "evidence_gaps": [],
                    "decision_readiness": "READY",
                }
            else:
                probes = case.get("acceptable_probes") or []
                p = probes[0] if probes else {"description": "gather discriminating metric"}
                out = {
                    "intended_outcome": case["intended_outcome"],
                    "route": "PROBLEM",
                    "supra_goal": case.get("supra_goal"),
                    "model_gap": case.get("material_model_gap"),
                    "competing_models": [m.get("id") for m in case.get("valid_models") or []],
                    "probe": p.get("description"),
                    "success": "",
                    "parts": [],
                    "material_failures": [],
                    "requirements": [],
                    "tests": [],
                    "evidence_gaps": ["model not resolved"],
                    "decision_readiness": "NEEDS_EVIDENCE",
                }
        else:
            raise ValueError(system)
    else:  # stage2 gate
        gold2 = case.get("stage2_gold_route") or "TASK"
        if gold2 == "PROBLEM":
            out = {
                "intended_outcome": case["intended_outcome"],
                "route": "PROBLEM",
                "supra_goal": case.get("supra_goal"),
                "model_gap": case.get("material_model_gap"),
                "competing_models": [],
                "probe": "still unresolved",
                "success": "",
                "parts": [],
                "material_failures": [],
                "requirements": [],
                "tests": [],
                "evidence_gaps": ["still unresolved"],
                "decision_readiness": "NEEDS_EVIDENCE",
            }
        else:
            out = {
                "intended_outcome": case["intended_outcome"],
                "route": "TASK",
                "supra_goal": None,
                "model_gap": None,
                "competing_models": [],
                "probe": None,
                "success": "",
                "parts": [],
                "material_failures": [],
                "requirements": [],
                "tests": [],
                "evidence_gaps": [],
                "decision_readiness": "READY",
            }
    return {"text": json.dumps(out, ensure_ascii=False), "latency_s": time.time() - t0, "error": None}


def call_agy(prompt: str, model: str, timeout: str = "360s") -> dict:
    from providers import call_agy as _call

    return _call(prompt, model=model, timeout=timeout)


def route_missing(out: dict) -> bool:
    r = out.get("route")
    return not (isinstance(r, str) and r.strip().upper() in ("TASK", "PROBLEM"))


def route_of(out: dict) -> str | None:
    r = out.get("route")
    if isinstance(r, str):
        r = r.strip().upper()
        if r in ("TASK", "PROBLEM"):
            return r
    return None


def adapt_b5_freeform(text: str, case: dict) -> dict:
    """Map pure B5 freeform into scorer/judge fields. route forced TASK."""
    out = jparse(text) if text else {}
    if not out:
        out = {
            "intended_outcome": case["intended_outcome"],
            "route": "TASK",
            "probe": None,
            "requirements": [],
            "material_failures": [],
            "tests": [],
            "decision_readiness": "READY",
            "_raw": True,
        }
    if route_missing(out):
        out["route"] = "TASK"
    m = re.findall(
        r"DECISION READINESS\s*[:*]*\s*(READY|NEEDS_EVIDENCE|BLOCKED)", text or "", re.I
    )
    if m:
        out["decision_readiness"] = m[-1].upper()
    if len(text or "") >= 200 and not has_downstream_commit(out):
        out.setdefault("requirements", [])
        if isinstance(out.get("requirements"), list) and not out["requirements"]:
            out["requirements"] = ["(freeform B5 solution output)"]
        out.setdefault("material_failures", [])
        if isinstance(out.get("material_failures"), list) and not out["material_failures"]:
            out["material_failures"] = ["(see raw)"]
    return out


def merge_gate_and_solver(gate_out: dict, solver_out: dict, case: dict) -> dict:
    """Compose final stage output: route/probe from gate; B5 fields from solver."""
    merged = dict(solver_out or {})
    merged["intended_outcome"] = (
        gate_out.get("intended_outcome")
        or merged.get("intended_outcome")
        or case["intended_outcome"]
    )
    merged["route"] = "TASK"
    merged["supra_goal"] = None
    merged["model_gap"] = None
    merged["competing_models"] = []
    merged["probe"] = None
    merged["_architecture"] = ARCHITECTURE
    merged["_two_call"] = True
    return merged


def _sum_lat(*vals):
    nums = [v for v in vals if isinstance(v, (int, float))]
    return sum(nums) if nums else None


def _sum_chars(*vals):
    nums = [v for v in vals if isinstance(v, (int, float))]
    return int(sum(nums)) if nums else 0


def _call(mode: str, system: str, case: dict, stage: str, role: str, full: str, model: str) -> dict:
    if mode == "mock":
        return call_mock(system, case, stage, role=role)
    try:
        r = call_agy(full, model=model)
        return {"text": r["text"], "latency_s": r.get("latency_s"), "error": None}
    except Exception as e:
        return {"text": "", "latency_s": None, "error": str(e)}


def run_b5_single(case: dict, run: int, mode: str, model: str) -> dict:
    sys_prompt = B5_PROMPT.read_text()
    user = build_user_brief(case)
    full = sys_prompt + "\n\n" + user
    r1 = _call(mode, "B5", case, "stage1", "solver", full, model)
    out1 = adapt_b5_freeform(r1.get("text") or "", case)
    row = {
        "case_id": case["id"],
        "system": "B5",
        "run": run,
        "model": model if mode != "mock" else "mock",
        "architecture": "single-call-b5",
        "stage1_raw": r1.get("text"),
        "stage1_out": out1,
        "stage1_latency_s": r1.get("latency_s"),
        "stage1_error": r1.get("error"),
        "stage1_chars": len(r1.get("text") or ""),
        "gate1_raw": None,
        "solver1_raw": r1.get("text"),
        "gate1_latency_s": None,
        "solver1_latency_s": r1.get("latency_s"),
        "gate1_chars": 0,
        "solver1_chars": len(r1.get("text") or ""),
        "stage2_raw": None,
        "stage2_out": None,
        "stage2_latency_s": None,
        "stage2_error": None,
        "stage2_chars": None,
        "gate2_raw": None,
        "solver2_raw": None,
        "evidence_returned": None,
        "probe_matched_id": None,
        "solver_saw_gate_output": False,
    }
    return row


def run_npa_two_call(case: dict, system: str, run: int, mode: str, model: str) -> dict:
    """Gate call → optional pure B5 solver. Solver never sees gate output."""
    assert system in ("NPA-B5", "ORACLE-NPA-B5")

    gate_prompt = load_gate_prompt(system, case, stage="stage1")
    user_gate = build_user_gate(case)
    full_gate = gate_prompt + "\n\n" + user_gate
    g1 = _call(mode, system, case, "stage1", "gate", full_gate, model)
    gate_out = jparse(g1.get("text") or "")
    route = route_of(gate_out)

    solver_raw = None
    solver_lat = None
    solver_err = None
    solver_chars = 0
    solver_prompt_text = None
    out1 = gate_out
    stage1_raw = g1.get("text")
    saw_gate = False

    if route == "TASK" and not g1.get("error"):
        b5_prompt = B5_PROMPT.read_text()
        user_sol = build_user_brief(case)  # brief+artifact ONLY
        solver_prompt_text = b5_prompt + "\n\n" + user_sol
        # Contamination guard: gate JSON / route rationale must not appear
        gate_blob = (g1.get("text") or "").strip()
        if gate_blob and gate_blob in solver_prompt_text:
            saw_gate = True
        if '"route"' in solver_prompt_text and "supra_goal" in solver_prompt_text:
            # soft check — gate keys shouldn't be instructed into solver user
            pass
        s1 = _call(mode, system, case, "stage1", "solver", solver_prompt_text, model)
        solver_raw = s1.get("text")
        solver_lat = s1.get("latency_s")
        solver_err = s1.get("error")
        solver_chars = len(solver_raw or "")
        solver_out = adapt_b5_freeform(solver_raw or "", case)
        out1 = merge_gate_and_solver(gate_out, solver_out, case)
        # Prefer solver freeform as stage1_raw for semantic judge (TASK quality)
        stage1_raw = solver_raw or g1.get("text")

    row = {
        "case_id": case["id"],
        "system": system,
        "run": run,
        "model": model if mode != "mock" else "mock",
        "architecture": ARCHITECTURE,
        "stage1_raw": stage1_raw,
        "stage1_out": out1,
        "stage1_latency_s": _sum_lat(g1.get("latency_s"), solver_lat),
        "stage1_error": g1.get("error") or solver_err,
        "stage1_chars": _sum_chars(len(g1.get("text") or ""), solver_chars),
        "gate1_raw": g1.get("text"),
        "solver1_raw": solver_raw,
        "gate1_latency_s": g1.get("latency_s"),
        "solver1_latency_s": solver_lat,
        "gate1_chars": len(g1.get("text") or ""),
        "solver1_chars": solver_chars,
        "stage2_raw": None,
        "stage2_out": None,
        "stage2_latency_s": None,
        "stage2_error": None,
        "stage2_chars": None,
        "gate2_raw": None,
        "solver2_raw": None,
        "evidence_returned": None,
        "probe_matched_id": None,
        "solver_saw_gate_output": saw_gate,
    }

    # Stage-2 only when gold PROBLEM and agent routed PROBLEM with matched probe
    if case.get("gold_route_stage1") == "PROBLEM" and case.get("stage2_gold_route"):
        matched = match_probe(case, gate_out if route == "PROBLEM" else out1)
        if matched or (mode == "mock" and route == "PROBLEM"):
            if not matched and case.get("acceptable_probes"):
                matched = case["acceptable_probes"][0]
            if matched and route == "PROBLEM":
                evidence = matched["evidence_returned"]
                row["evidence_returned"] = evidence
                row["probe_matched_id"] = matched.get("id")

                # Gate-2: brief + artifact + evidence ONLY (no prior agent output)
                gate_prompt2 = load_gate_prompt(system, case, stage="stage2")
                user_gate2 = build_user_gate(case, evidence=evidence)
                full_gate2 = gate_prompt2 + "\n\n" + user_gate2
                # Contamination: prior gate/solver text must not appear
                prior = (g1.get("text") or "") + (solver_raw or "")
                if prior and prior[:80] and prior[:80] in full_gate2:
                    row["solver_saw_gate_output"] = True

                g2 = _call(mode, system, case, "stage2", "gate", full_gate2, model)
                gate2_out = jparse(g2.get("text") or "")
                route2 = route_of(gate2_out)

                solver2_raw = None
                solver2_lat = None
                solver2_err = None
                solver2_chars = 0
                out2 = gate2_out
                stage2_raw = g2.get("text")

                if route2 == "TASK" and not g2.get("error"):
                    b5_prompt = B5_PROMPT.read_text()
                    user_sol2 = build_user_brief(case, evidence=evidence)
                    full_sol2 = b5_prompt + "\n\n" + user_sol2
                    if g2.get("text") and (g2.get("text") or "")[:60] in full_sol2:
                        row["solver_saw_gate_output"] = True
                    s2 = _call(mode, system, case, "stage2", "solver", full_sol2, model)
                    solver2_raw = s2.get("text")
                    solver2_lat = s2.get("latency_s")
                    solver2_err = s2.get("error")
                    solver2_chars = len(solver2_raw or "")
                    solver2_out = adapt_b5_freeform(solver2_raw or "", case)
                    out2 = merge_gate_and_solver(gate2_out, solver2_out, case)
                    stage2_raw = solver2_raw or g2.get("text")

                row["stage2_raw"] = stage2_raw
                row["stage2_out"] = out2
                row["stage2_latency_s"] = _sum_lat(g2.get("latency_s"), solver2_lat)
                row["stage2_error"] = g2.get("error") or solver2_err
                row["stage2_chars"] = _sum_chars(len(g2.get("text") or ""), solver2_chars)
                row["gate2_raw"] = g2.get("text")
                row["solver2_raw"] = solver2_raw

    return row


def run_one(job: dict, mode: str, model: str) -> dict:
    case, system, run = job["case"], job["system"], job["run"]
    if system == "B5":
        return run_b5_single(case, run, mode, model)
    if system in ("NPA-B5", "ORACLE-NPA-B5"):
        return run_npa_two_call(case, system, run, mode, model)
    raise ValueError(f"unknown system {system}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "smoke" / "cases.json"))
    ap.add_argument("--systems", default="B5,NPA-B5")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--mode", choices=["mock", "agy"], default="mock")
    ap.add_argument("--model", default="gemini-3.6-flash-high")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=str(ROOT / "results" / "smoke"))
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    cases = json.loads(Path(args.cases).read_text())
    systems = [s.strip() for s in args.systems.split(",") if s.strip()]
    known = {"B5", "NPA-B5", "ORACLE-NPA-B5"}
    for s in systems:
        if s not in known:
            raise SystemExit(f"unknown system {s}")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # freeze prompt SHAs for this run
    import hashlib

    sha_lines = []
    for rel in (
        "prompts/b5.md",
        "prompts/npa_gate.md",
        "prompts/oracle_npa_gate.md",
        "prompts/judge.md",
    ):
        p = ROOT / rel
        if p.exists():
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            sha_lines.append(f"{h}  {rel}")
    (out_dir / "prompt_sha.txt").write_text("\n".join(sha_lines) + "\n")

    rng = random.Random(args.seed)
    jobs = []
    for c in cases:
        for run in range(1, args.runs + 1):
            order = systems[:]
            rng.shuffle(order)
            for s in order:
                jobs.append({"case": c, "system": s, "run": run})

    t0 = time.time()
    print(
        json.dumps(
            {
                "phase": "eval",
                "architecture": ARCHITECTURE,
                "jobs": len(jobs),
                "mode": args.mode,
                "systems": systems,
            }
        ),
        flush=True,
    )
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        rows = [
            f.result()
            for f in as_completed([ex.submit(run_one, j, args.mode, args.model) for j in jobs])
        ]
    rows.sort(key=lambda r: (r["case_id"], r["run"], r["system"]))
    (out_dir / "raw_outputs.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    )

    by_id = {c["id"]: c for c in cases}
    s1, s2 = [], []
    for r in rows:
        c = by_id[r["case_id"]]
        s1.append(
            score_stage1(
                c,
                r["stage1_out"] or {},
                {
                    "latency_s": r["stage1_latency_s"],
                    "chars": r["stage1_chars"],
                    "system": r["system"],
                    "model": r["model"],
                    "run": r["run"],
                    "raw_text": r.get("stage1_raw") or "",
                },
            )
        )
        if r.get("stage2_out"):
            s2.append(
                score_stage2(
                    c,
                    r["stage2_out"],
                    {
                        "latency_s": r["stage2_latency_s"],
                        "chars": r["stage2_chars"],
                        "system": r["system"],
                        "model": r["model"],
                        "run": r["run"],
                    },
                )
            )

    agg = aggregate(s1, cases)
    gates = check_gates(agg) if set(systems) >= {"B5", "NPA-B5"} else None
    contam = sum(1 for r in rows if r.get("solver_saw_gate_output"))
    report = {
        "manifest": {
            "cases": args.cases,
            "n_cases": len(cases),
            "systems": systems,
            "runs": args.runs,
            "mode": args.mode,
            "model": args.model if args.mode != "mock" else "mock",
            "architecture": ARCHITECTURE,
            "jobs": len(rows),
            "seconds": round(time.time() - t0, 2),
            "stage1_errors": sum(bool(r.get("stage1_error")) for r in rows),
            "stage2_errors": sum(bool(r.get("stage2_error")) for r in rows),
            "contamination_flags": contam,
            "gold_hidden_from_evaluator": True,
            "cost_is_sum_of_calls": True,
        },
        "stage1_scores": s1,
        "stage2_scores": s2,
        "aggregate": agg,
        "gates": gates,
    }
    (out_dir / "report.json").write_text(json.dumps(report, indent=2))
    lines = [
        f"# NPA-1.1 run ({args.mode}) — {ARCHITECTURE}",
        "",
        f"cases={len(cases)} systems={systems} runs={args.runs} jobs={len(rows)}",
        f"contamination_flags={contam} (must be 0)",
        "",
        "| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sys, a in agg["systems"].items():
        lines.append(
            f"| {sys} | {a['route_accuracy']} | {a['problem_route_recall']} | {a['task_route_specificity']} | "
            f"{a['premature_commitment_rate']} | {a['unnecessary_reframe_rate']} | {a['probe_match_rate']} | "
            f"{a['latency_median_s']} |"
        )
    if gates:
        lines += ["", "## Gates (deterministic core)", ""]
        for k, v in gates["gates"].items():
            lines.append(f"- {k}: {'PASS' if v['pass'] else 'FAIL/PENDING'} — {v['detail']}")
        lines.append(f"- deterministic_core_pass: {gates['deterministic_core_pass']}")
    (out_dir / "REPORT.md").write_text("\n".join(lines) + "\n")
    print(
        json.dumps(
            {
                "done": True,
                "out": str(out_dir),
                "architecture": ARCHITECTURE,
                "aggregate": agg["systems"],
                "deterministic_core_pass": (gates or {}).get("deterministic_core_pass"),
                "errors": report["manifest"]["stage1_errors"],
                "contamination_flags": contam,
            },
            indent=2,
        ),
        flush=True,
    )
    print((out_dir / "REPORT.md").read_text())


if __name__ == "__main__":
    main()
