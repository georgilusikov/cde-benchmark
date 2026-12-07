#!/usr/bin/env python3
"""Retry every errored/empty row exactly once (agy start failures), solver or judge, and log it to RETRIES.md.
  python3 pt6/retry.py --run-dir D --phase solver --model gemini-4-hydrogen-high
  python3 pt6/retry.py --run-dir D --phase judge --cases C --model gemini-4-neon-medium
"""
import argparse
import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--phase", choices=["solver", "judge"], required=True)
    ap.add_argument("--cases", default="")
    ap.add_argument("--model", required=True)
    a = ap.parse_args()
    d = Path(a.run_dir)
    if a.phase == "solver":
        run6 = load_mod("pt6_run", REPO / "pt6" / "run.py")
        pt1 = run6.pt1
        f = d / "raw_outputs.jsonl"
        rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        cases = {c["id"]: c for c in json.loads(Path(a.cases).read_text())}
        bad = [i for i, r in enumerate(rows) if r.get("stage1_error") or not r.get("stage1_raw")]
        jobs = [{"case": cases[rows[i]["case_id"]], "system": rows[i]["system"], "run": rows[i]["run"]} for i in bad]
        with ThreadPoolExecutor(8) as ex:
            new = list(ex.map(lambda j: pt1.run_one(j, "agy", a.model), jobs))
        log = [(rows[i]["case_id"], rows[i]["system"], rows[i]["run"], (rows[i].get("stage1_error") or "empty")[:90],
                "ok" if not n["stage1_error"] and n["stage1_raw"] else "still error") for i, n in zip(bad, new)]
        for i, n in zip(bad, new):
            rows[i] = n
    else:
        js = load_mod("judge_semantic", REPO / "npa1" / "runner" / "judge_semantic.py")
        f = d / "semantic_judgments.jsonl"
        rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        cases = {c["id"]: c for c in json.loads(Path(a.cases).read_text())}
        raw = {(r["case_id"], r["system"], r["run"]): r for r in
               (json.loads(x) for x in (d / "raw_outputs.jsonl").read_text().splitlines() if x.strip())}
        bad = [i for i, r in enumerate(rows) if r.get("error") or not r.get("judgment")]
        tasks = [{"case": cases[rows[i]["case_id"]], "row": raw[(rows[i]["case_id"], rows[i]["system"], rows[i]["run"])]} for i in bad]
        with ThreadPoolExecutor(8) as ex:
            new = list(ex.map(lambda t: js.one(t, a.model, "agy"), tasks))
        log = [(rows[i]["case_id"], rows[i]["system"], rows[i]["run"], (rows[i].get("error") or "empty judgment")[:90],
                "ok" if not n["error"] and n["judgment"] else "still error") for i, n in zip(bad, new)]
        for i, n in zip(bad, new):
            rows[i] = n
        js.merge_semantic(d, rows)
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    lines = [f"\n## {a.phase} ({f.name}): {len(bad)} errored rows retried once\n", "| case_id | system | run | original error | retry |", "|---|---|---|---|---|"]
    lines += [f"| {c} | {s} | {r} | {e} | {o} |" for c, s, r, e, o in log]
    lines.append(f"\nStill errored after retry: {sum(o != 'ok' for *_, o in log)} of {len(rows)} (dropped as missing, not scored 0).\n")
    with (d / "RETRIES.md").open("a") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
