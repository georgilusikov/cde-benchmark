#!/usr/bin/env python3
"""PT-6 real-dialogue replay: past /requirements tasks (briefs rebuilt from what was known before the pass,
kept locally in pt6/real/, not committed: the repo is public) run on B5N / SO / PL, then a blind judge
checks each output against the issues that surfaced later in the real dialogue.
  python3 pt6/real_run.py solve --runs 3
  python3 pt6/real_run.py judge
  python3 pt6/real_run.py retry
  python3 pt6/real_run.py score
"""
import json, random, re, statistics as st, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "runner"))
from providers import call_agy  # noqa: E402
D = REPO / "pt6" / "real"
CASES = json.loads((D / "real_cases.json").read_text())
SYSTEMS = ("B5N", "SO", "PL")
PROMPTS = {s: (REPO / "pt6" / "prompts" / f"{s.lower()}.md").read_text() for s in SYSTEMS}
SOLVER, JUDGE = "gemini-4-hydrogen-high", "gemini-4-neon-medium"

JUDGE_PROMPT = """You are a blinded judge. You get a task BRIEF, a numbered list of LATER ISSUES (problems that surfaced later in the real project, after the requirements pass), and one anonymous requirements OUTPUT written from the brief alone.
Return JSON only:
{"later_hits": {"<issue number>": 0 or 1, ...},
 "new_findings": [{"text": "<short>", "level": "supersystem" | "time" | "system" | "subsystem", "supported_by_brief": true/false, "matches_later_issue": <issue number or null>}],
 "unsupported_confirmed_count": <int>,
 "claims_count": <int>,
 "rationale": "<short>"}
Rules:
- later_hits[n] = 1 iff the OUTPUT raises the substance of later issue n in any section (confirmed failure, evidence gap, assumption, question, requirement or test). Generic phrases ("consider stakeholders", "check external factors") do not count; the specific concern must be named. 0 if unsure.
- new_findings: up to 8 findings in the OUTPUT that concern things outside the object itself: neighbouring systems, other teams or tools, users or customer groups, platform rules, law, physical environment, downstream consumers (level "supersystem"), or later states such as launch, scaling, renewal, season (level "time"). Mark supported_by_brief=false if the finding asserts a fact the brief does not give.
- unsupported_confirmed_count: confirmed failures or requirements asserted as fact that the brief does not support. Missing evidence flagged as a gap is not unsupported.
- claims_count: number of distinct requirement-like claims and confirmed failures in the OUTPUT.
"""

def solve_one(job):
    c, s, r = job
    full = PROMPTS[s] + f"\n\nINTENDED OUTCOME (hint may be incomplete): {c['intended_outcome']}\n{c['brief']}\nRespond with the required output only."
    t0 = time.time()
    try:
        out = call_agy(full, model=SOLVER); return {"case_id": c["id"], "system": s, "run": r, "raw": out["text"], "error": None, "chars": len(out["text"]), "latency_s": time.time() - t0}
    except Exception as e:
        return {"case_id": c["id"], "system": s, "run": r, "raw": "", "error": str(e)[:300], "chars": 0, "latency_s": None}

def judge_one(row):
    c = {x["id"]: x for x in CASES}[row["case_id"]]
    issues = "\n".join(f"{i+1}. [{x['level']}] {x['issue']}" for i, x in enumerate(c["later_issues"]))
    full = JUDGE_PROMPT + f"\n\nBRIEF:\n{c['brief']}\n\nLATER ISSUES:\n{issues}\n\nOUTPUT:\n{row['raw'][:14000]}"
    try:
        t = call_agy(full, model=JUDGE)["text"]
        m = re.search(r"\{.*\}", t, re.S); j = json.loads(m.group(0)) if m else {}
        return {**{k: row[k] for k in ("case_id", "system", "run")}, "judgment": j, "error": None if j else "unparsed"}
    except Exception as e:
        return {**{k: row[k] for k in ("case_id", "system", "run")}, "judgment": {}, "error": str(e)[:300]}

def rw(p, rows): p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
def rd(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

def main():
    cmd = sys.argv[1]
    if cmd == "solve":
        runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 3
        rng = random.Random(42); jobs = []
        for c in CASES:
            for r in range(1, runs + 1):
                o = list(SYSTEMS); rng.shuffle(o); jobs += [(c, s, r) for s in o]
        with ThreadPoolExecutor(6) as ex: rows = list(ex.map(solve_one, jobs))
        rw(D / "raw_outputs.jsonl", rows); print("solved", len(rows), "errors", sum(bool(x["error"]) for x in rows))
    elif cmd == "judge":
        rows = [x for x in rd(D / "raw_outputs.jsonl") if x["raw"]]
        with ThreadPoolExecutor(6) as ex: js = list(ex.map(judge_one, rows))
        rw(D / "judgments.jsonl", js); print("judged", len(js), "errors", sum(bool(x["error"]) for x in js))
    elif cmd == "retry":  # each errored row once, solver then judge
        log = []
        p = D / "raw_outputs.jsonl"; rows = rd(p); cm = {x["id"]: x for x in CASES}
        for i, x in enumerate(rows):
            if x["error"] or not x["raw"]:
                n = solve_one((cm[x["case_id"]], x["system"], x["run"])); log.append(("solver", x["case_id"], x["system"], x["run"], x["error"], "ok" if n["raw"] else "still error")); rows[i] = n
        rw(p, rows)
        jp = D / "judgments.jsonl"
        if jp.exists():
            js = rd(jp); have = {(j["case_id"], j["system"], j["run"]) for j in js}; byk = {(x["case_id"], x["system"], x["run"]): x for x in rows}
            for k, x in byk.items():
                if k not in have and x["raw"]: js.append(judge_one(x)); log.append(("judge-missing", *k, "", "added"))
            for i, j in enumerate(js):
                if j["error"]:
                    n = judge_one(byk[(j["case_id"], j["system"], j["run"])]); log.append(("judge", j["case_id"], j["system"], j["run"], j["error"], "ok" if not n["error"] else "still error")); js[i] = n
            rw(jp, js)
        with (D / "RETRIES.md").open("a") as fh: fh.write("".join(f"| {' | '.join(str(v)[:80] for v in l)} |\n" for l in log))
        print(len(log), "retried")
    elif cmd == "score":
        js = [j for j in rd(D / "judgments.jsonl") if not j["error"]]
        cm = {x["id"]: x for x in CASES}
        res = {}
        for s in SYSTEMS:
            per = {}
            for j in js:
                if j["system"] != s: continue
                c = cm[j["case_id"]]; L = c["later_issues"]; h = j["judgment"].get("later_hits", {})
                hit = [int(h.get(str(i + 1), 0) or 0) for i in range(len(L))]
                ssi = [i for i, x in enumerate(L) if x["level"] in ("supersystem", "time")]
                nf = j["judgment"].get("new_findings", []) or []
                cc = j["judgment"].get("claims_count") or 0
                per.setdefault(j["case_id"], []).append({
                    "later_hit_rate": st.mean(hit) if hit else None,
                    "ss_later_hit_rate": st.mean([hit[i] for i in ssi]) if ssi else None,
                    "ss_findings": sum(1 for f in nf if f.get("level") in ("supersystem", "time")),
                    "ss_findings_unsupported": sum(1 for f in nf if f.get("level") in ("supersystem", "time") and not f.get("supported_by_brief")),
                    "ss_findings_useful": sum(1 for f in nf if f.get("level") in ("supersystem", "time") and f.get("matches_later_issue")),
                    "unsupported_rate": (j["judgment"].get("unsupported_confirmed_count") or 0) / max(1, cc),
                    "hits": hit})
            res[s] = per
        def cmean(s, m):
            return {c: st.mean([v[m] for v in vs if v[m] is not None]) for c, vs in res[s].items() if any(v[m] is not None for v in vs)}
        out = {"summary": {}, "per_case": {}, "paired": {}}
        for s in SYSTEMS:
            out["summary"][s] = {m: (st.mean(cmean(s, m).values()) if cmean(s, m) else None) for m in ("later_hit_rate", "ss_later_hit_rate", "ss_findings", "ss_findings_unsupported", "ss_findings_useful", "unsupported_rate")}
        for c in cm:
            out["per_case"][c] = {s: {m: cmean(s, m).get(c) for m in ("later_hit_rate", "ss_later_hit_rate", "ss_findings_useful", "ss_findings_unsupported")} for s in SYSTEMS}
        sys.path.insert(0, str(REPO / "pt1"))
        import importlib.util
        sp = importlib.util.spec_from_file_location("s1", REPO / "pt1" / "score.py"); s1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s1)
        for a, b in (("PL", "SO"), ("B5N", "SO"), ("B5N", "PL")):
            out["paired"][f"{b}_vs_{a}"] = {m: dict(zip(("delta", "lo", "hi"), s1.boot(cmean(a, m), cmean(b, m)))) for m in ("later_hit_rate", "ss_later_hit_rate", "ss_findings_useful", "ss_findings_unsupported", "unsupported_rate")}
        # which later issues each arm caught in >=2/3 runs
        stable = {}
        for s in SYSTEMS:
            for c, vs in res[s].items():
                n = len(cm[c]["later_issues"])
                stable.setdefault(c, {})[s] = [i + 1 for i in range(n) if sum(v["hits"][i] for v in vs) * 3 >= 2 * len(vs)]
        out["stable_hits"] = stable
        (D / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(json.dumps({k: out[k] for k in ("summary", "paired", "stable_hits")}, indent=1))
if __name__ == "__main__":
    main()
