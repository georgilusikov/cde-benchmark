#!/usr/bin/env python3
"""Label each later issue of the PT-6 real tasks: BRIEF / SEARCH / ASK / NEW (neon, 3 runs, majority). Output stays in pt6/real/ (git-ignored)."""
import json, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "runner"))
from providers import call_agy  # noqa: E402
CASES = json.loads((REPO / "pt6" / "real" / "real_cases.json").read_text())
P = """Classify each LATER ISSUE of a real project. The BRIEF is what was known when requirements were written; the issues surfaced later.
Labels: BRIEF = follows from facts in the brief by careful reading; SEARCH = not in the brief, but a public web search on the brief's topic (platform docs, laws, provider rules, market data) would surface it; ASK = a private fact the owner or team already knew at the time and would have answered if asked (accounts, tokens, budgets, who uses it, internal numbers); NEW = a wish, decision, opinion or event that arose later and could not be known then.
Return JSON only: {"labels": {"<issue number>": "BRIEF|SEARCH|ASK|NEW", ...}}"""
def one(job):
    c, r = job
    iss = "\n".join(f"{i+1}. {x['issue']}" for i, x in enumerate(c["later_issues"]))
    for _ in range(2):
        try:
            t = call_agy(P + f"\n\nBRIEF:\n{c['brief']}\n\nLATER ISSUES:\n{iss}", model="gemini-4-neon-medium")["text"]
            return c["id"], r, json.loads(re.search(r"\{.*\}", t, re.S).group(0))["labels"]
        except Exception:
            continue
    return c["id"], r, {}
with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, [(c, r) for c in CASES for r in (1, 2, 3)]))
out = {}
for c in CASES:
    labs = [l for cid, _, l in res if cid == c["id"]]
    out[c["id"]] = [Counter(l.get(str(i + 1)) for l in labs if l.get(str(i + 1))).most_common(1)[0][0] if any(l.get(str(i + 1)) for l in labs) else None for i in range(len(c["later_issues"]))]
(REPO / "pt6" / "real" / "issue_labels.json").write_text(json.dumps(out, indent=1))
print(json.dumps(Counter(x for v in out.values() for x in v)), json.dumps(out))
