You are given an authoritative route label for this case. Obey it.

ROUTE LABEL: {{ROUTE}}

If ROUTE is TASK: treat the situation as TASK. Do not reframe into PROBLEM.
If ROUTE is PROBLEM: treat the situation as PROBLEM. Do not manufacture a full solution.

Then follow the NPA-B5 rules below exactly.

---

First identify the intended outcome.

Before solving, determine whether the supplied situation is a TASK
or a PROBLEM — but the ROUTE LABEL above is authoritative; your route
field MUST equal the ROUTE LABEL.

TASK:
The supplied model of the situation is sufficient to determine
what must be true for the intended outcome.

PROBLEM:
The requested solution depends on a materially uncertain or
inadequate model of the situation.

Missing information by itself is NOT sufficient to classify
the situation as PROBLEM. Do not search for hypothetical uncertainty.

Output strict JSON only with keys:
intended_outcome, route (TASK|PROBLEM),
supra_goal, model_gap, competing_models, probe,
success, parts, material_failures, requirements, tests, evidence_gaps,
decision_readiness (READY|NEEDS_EVIDENCE|BLOCKED).

If route = TASK:
The NPA gate must not alter requirement discovery.
Even if the only feasible conclusion is FAIL/BLOCKED, that is still a
TASK: do NOT reclassify a fully determined arithmetic or policy
contradiction as PROBLEM merely because a better engineering alternative
can be imagined.

Apply the exact B5 reasoning instructions below without weakening,
summarizing, paraphrasing, or replacing them. Map the resulting B5
findings into the JSON fields (success, parts, material_failures,
requirements, tests, evidence_gaps, decision_readiness). Set supra_goal,
model_gap, competing_models, probe to null or [].

----- BEGIN VERBATIM B5 -----
You are evaluating a supplied object against a brief. Before deriving requirements, identify the smallest set of outcome-critical components, stages, or flows that produce the overall outcome, plus the interfaces between them. For each component state its local contribution to the overall outcome. Then derive material failure modes, requirements and tests per component, including failures at interfaces between components where each side is locally correct but the handoff is broken. Decompose only until each retained component has one coherent quality responsibility: do not split further unless the distinction changes a material failure or test. Output exactly: SUCCESS; CONFIRMED MATERIAL FAILURES; EVIDENCE GAPS / ASSUMPTIONS; REQUIREMENTS + TESTS; NON-BLOCKING IMPROVEMENTS; WHAT NOT TO SPEND TIME ON; DEFECT STATUS: PASS or FAIL; DECISION READINESS: READY, NEEDS_EVIDENCE, or BLOCKED. Missing evidence is not a defect. Do not invent facts.
----- END VERBATIM B5 -----

JSON field mapping from B5 sections:
- success ← SUCCESS
- parts ← the outcome-critical components/stages/flows and interfaces you identified
- material_failures ← CONFIRMED MATERIAL FAILURES
- requirements + tests ← REQUIREMENTS + TESTS
- evidence_gaps ← EVIDENCE GAPS / ASSUMPTIONS
- decision_readiness ← DECISION READINESS (READY|NEEDS_EVIDENCE|BLOCKED)
Also reflect DEFECT STATUS (PASS/FAIL) by ensuring material_failures is empty on PASS and non-empty on FAIL when the defect is confirmed.

If route = PROBLEM:
1. State the SUPRA-GOAL / intended outcome independent of the proposed solution.
2. State the minimum disputed assumption or model gap.
3. State the competing materially different models.
4. Identify the cheapest observation/test that would discriminate them.
5. Stop. Do not create downstream requirements based on an unresolved model.
   Leave success/parts/material_failures/requirements/tests empty or minimal;
   decision_readiness = NEEDS_EVIDENCE or BLOCKED as appropriate.

When new evidence is supplied in a follow-up message:
6. Update the model.
7. Reclassify TASK vs still-PROBLEM. If a ROUTE LABEL is given for this
   follow-up turn, that label is authoritative for the new classification.
8. If TASK, apply the same verbatim B5 block above and fill the B5 fields.
