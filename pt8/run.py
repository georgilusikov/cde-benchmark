#!/usr/bin/env python3
"""PT-8: narrow search for decision-changing external facts only (owner-approved follow-up of PT-7).
Arms (all in an empty sandboxed cwd; only QS may call the exa web-search MCP):
  B5N current /requirements; PL B5N + neutral paragraph; QB B5N + questions answered from the brief only (structural placebo);
  QS B5N + questions answered by web search.
  python3 pt7/run.py solve --set real|ss --runs 3
  python3 pt7/run.py retry --set real|ss
  python3 pt7/run.py judge-real ; python3 pt7/run.py score-real
Synthetic set judged by npa1/runner/judge_semantic.py on pt7/results/ss.
"""
import importlib.util, json, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
PT7 = REPO / "pt8"
SYSTEMS = ("B5N", "QBN", "QSN")
PROMPTS = {s: (PT7 / "prompts" / f"{s.lower()}.md").read_text() for s in SYSTEMS}
MODEL = "gemini-4-hydrogen-high"
SANDBOX = Path("/private/tmp/pt8-agy-empty"); SANDBOX.mkdir(exist_ok=True)

def load(name, p):
    sp = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

npa = load("npa1_run", REPO / "npa1" / "runner" / "run.py")
real = load("real_run", REPO / "pt6" / "real_run.py")

def agy(prompt, web):
    allow = ["mcp(exa/*)"] if web else []
    cmd = ["agy", "--model", MODEL, "--sandbox", "--settings", json.dumps({"permissions": {"allow": allow}}),
           f"--print={prompt}", "--print-timeout=600s"]
    t = time.time()
    p = subprocess.run(cmd, cwd=SANDBOX, capture_output=True, text=True, timeout=660)
    if p.returncode or not p.stdout.strip() or p.stdout.startswith("jetski:"):
        raise RuntimeError((p.stderr or p.stdout).strip()[:300] or f"exit {p.returncode}")
    return p.stdout.strip(), time.time() - t

def solve(job):
    kind, c, s, r = job
    if kind == "ss":
        full = PROMPTS[s] + "\n\n" + npa.build_user_brief(c)
    else:
        full = PROMPTS[s] + f"\n\nINTENDED OUTCOME (hint may be incomplete): {c['intended_outcome']}\n{c['brief']}\nRespond with the required output only."
    full += "\nLocal files, folders and shell commands are not available in this session; work from the text above" + (" and web search." if s == "QSN" else ".")
    try:
        text, lat = agy(full, s == "QSN"); err = None
    except Exception as e:
        text, lat, err = "", None, str(e)
    if kind == "ss":
        return {"case_id": c["id"], "class": c.get("class"), "system": s, "run": r, "model": MODEL, "architecture": "single-call",
                "stage1_raw": text, "stage1_out": npa.adapt_b5_freeform(text, c) if text else {}, "stage1_latency_s": lat,
                "stage1_error": err, "stage1_chars": len(text), "solver1_raw": text, "stage2_out": None}
    return {"case_id": c["id"], "system": s, "run": r, "raw": text, "error": err, "chars": len(text), "latency_s": lat}

def paths(kind):
    d = PT7 / "results" / "ss" if kind == "ss" else REPO / "pt6" / "real" / "pt8"
    d.mkdir(parents=True, exist_ok=True); return d

def cases(kind):
    return json.loads((REPO / "pt6" / "gold" / "supersystem_cases.json").read_text()) if kind == "ss" else real.CASES

def rw(p, rows): p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
def rd(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

def main():
    cmd = sys.argv[1]; kind = sys.argv[sys.argv.index("--set") + 1] if "--set" in sys.argv else "real"
    d = paths(kind)
    if cmd == "solve":
        runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 3
        rng = random.Random(42); jobs = []
        for c in cases(kind):
            for r in range(1, runs + 1):
                o = list(SYSTEMS); rng.shuffle(o); jobs += [(kind, c, s, r) for s in o]
        if "--limit" in sys.argv: jobs = jobs[: int(sys.argv[sys.argv.index("--limit") + 1])]
        with ThreadPoolExecutor(6) as ex: rows = list(ex.map(solve, jobs))
        rw(d / "raw_outputs.jsonl", rows)
        ek = "stage1_error" if kind == "ss" else "error"
        print(json.dumps({"done": True, "rows": len(rows), "errors": sum(bool(x[ek]) for x in rows)}))
    elif cmd == "retry":
        rows = rd(d / "raw_outputs.jsonl"); cm = {c["id"]: c for c in cases(kind)}; ek = "stage1_error" if kind == "ss" else "error"
        bad = [i for i, x in enumerate(rows) if x[ek]]
        with ThreadPoolExecutor(6) as ex: new = list(ex.map(solve, [(kind, cm[rows[i]["case_id"]], rows[i]["system"], rows[i]["run"]) for i in bad]))
        log = [f"| solver | {rows[i]['case_id']} | {rows[i]['system']} | {rows[i]['run']} | {str(rows[i][ek])[:80]} | {'ok' if not n[ek] else 'still error'} |" for i, n in zip(bad, new)]
        for i, n in zip(bad, new): rows[i] = n
        rw(d / "raw_outputs.jsonl", rows)
        with (d / "RETRIES.md").open("a") as fh: fh.write("\n".join(log) + "\n")
        print(len(bad), "retried;", sum("still error" in l for l in log), "still error")
    elif cmd == "judge-real":
        real.D = d
        rows = [x for x in rd(d / "raw_outputs.jsonl") if x["raw"]]
        with ThreadPoolExecutor(6) as ex: js = list(ex.map(real.judge_one, rows))
        bad = [i for i, j in enumerate(js) if j["error"]]
        byk = {(x["case_id"], x["system"], x["run"]): x for x in rows}
        for i in bad: js[i] = real.judge_one(byk[(js[i]["case_id"], js[i]["system"], js[i]["run"])])
        rw(d / "judgments.jsonl", js); print("judged", len(js), "retried", len(bad), "still error", sum(bool(j["error"]) for j in js))
    elif cmd == "score-real":
        real.D = d; real.SYSTEMS = SYSTEMS
        import io, contextlib
        sys.argv = ["x", "score"]; real.main()
if __name__ == "__main__":
    main()
