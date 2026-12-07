#!/usr/bin/env python3
"""PT-7 scorer (decision frozen in pt7/PREREGISTRATION.md). Writes public-safe aggregates to pt7/results/score.json."""
import importlib.util, json, re, statistics as st
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("s1", REPO / "pt1" / "score.py"); s1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s1)
SYS = ("B5N", "PL", "QB", "QS")
RD = REPO / "pt6" / "real"
cases = {c["id"]: c for c in json.loads((RD / "real_cases.json").read_text())}
labels = json.loads((RD / "issue_labels.json").read_text())
js = [json.loads(x) for x in (RD / "pt7" / "judgments.jsonl").read_text().splitlines() if x.strip()]
raw = {(r["case_id"], r["system"], r["run"]): r for r in (json.loads(x) for x in (RD / "pt7" / "raw_outputs.jsonl").read_text().splitlines() if x.strip())}
per = {s: {} for s in SYS}
for j in js:
    if j["error"]: continue
    c = cases[j["case_id"]]; n = len(c["later_issues"]); h = j["judgment"].get("later_hits", {})
    hit = [int(h.get(str(i + 1), 0) or 0) for i in range(n)]
    row = {"all": st.mean(hit), "unsupported": (j["judgment"].get("unsupported_confirmed_count") or 0) / max(1, j["judgment"].get("claims_count") or 0)}
    for lab in ("BRIEF", "SEARCH", "ASK", "NEW"):
        idx = [i for i in range(n) if labels[c["id"]][i] == lab]
        row[lab] = st.mean([hit[i] for i in idx]) if idx else None
        row[lab + "_hits"] = sum(hit[i] for i in idx)
    r = raw[(j["case_id"], j["system"], j["run"])]
    row["chars"] = r["chars"]; row["latency_s"] = r["latency_s"]; row["urls"] = len(set(re.findall(r"https?://[^\s)\]>`'\"|]+", r["raw"])))
    per[j["system"]].setdefault(j["case_id"], []).append(row)
def cm(s, m): return {c: st.mean([v[m] for v in vs if v[m] is not None]) for c, vs in per[s].items() if any(v[m] is not None for v in vs)}
real = {"summary": {s: {m: (st.mean(cm(s, m).values()) if cm(s, m) else None) for m in ("all", "BRIEF", "SEARCH", "ASK", "NEW", "unsupported", "chars", "latency_s", "urls")} for s in SYS},
        "label_counts": {l: sum(v.count(l) for v in labels.values()) for l in ("BRIEF", "SEARCH", "ASK", "NEW")},
        "paired": {f"{b}_vs_{a}": {m: dict(zip(("delta", "lo", "hi"), s1.boot(cm(a, m), cm(b, m)))) for m in ("all", "SEARCH", "ASK", "unsupported")}
                   for a, b in (("QB", "QS"), ("B5N", "QS"), ("PL", "QS"), ("B5N", "QB"), ("B5N", "PL"))},
        "search_issue_hits_total_runs": {s: sum(v["SEARCH_hits"] for vs in per[s].values() for v in vs) for s in SYS}}
rows = s1.per_row(REPO / "pt7" / "results" / "ss")
ss = {"summary": {}, "paired": {}}
for s in SYS:
    ss["summary"][s] = {m: (st.mean(s1.case_means(rows, s, m).values()) if s1.case_means(rows, s, m) else None) for m in ("requirement_recall", "unsupported_confirmed_rate", "readiness_correct")}
    cr = {c: v for c, v in s1.case_means(rows, s, "readiness_correct").items() if "clean" in c}
    dr = {c: v for c, v in s1.case_means(rows, s, "readiness_correct").items() if "def" in c}
    ss["summary"][s]["clean_ready_rate"] = st.mean(cr.values()) if cr else None
    ss["summary"][s]["defect_blocked_rate"] = st.mean(dr.values()) if dr else None
for a, b in (("B5N", "QS"), ("QB", "QS"), ("B5N", "QB")):
    ss["paired"][f"{b}_vs_{a}"] = {m: dict(zip(("delta", "lo", "hi"), s1.boot(s1.case_means(rows, a, m), s1.case_means(rows, b, m)))) for m in ("requirement_recall", "unsupported_confirmed_rate", "readiness_correct")}
p = real["paired"]
g1 = p["QS_vs_QB"]["all"]["lo"] > 0 and p["QS_vs_QB"]["all"]["delta"] > 0 and p["QS_vs_B5N"]["all"]["lo"] > 0 and p["QS_vs_B5N"]["all"]["delta"] > 0
sm = ss["summary"]; sp_ = ss["paired"]["QS_vs_B5N"]
g2 = sm["QS"]["clean_ready_rate"] >= sm["B5N"]["clean_ready_rate"] and sp_["requirement_recall"]["delta"] >= -0.02 and sp_["unsupported_confirmed_rate"]["delta"] <= 0.01
g3 = p["QS_vs_B5N"]["unsupported"]["delta"] <= 0.02
out = {"real": real, "synthetic": ss, "gates": {"real_benefit": g1, "synthetic_no_harm_no_overcaution": g2, "real_unsupported": g3}, "ADOPT_QS": bool(g1 and g2 and g3)}
(REPO / "pt7" / "results" / "score.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
