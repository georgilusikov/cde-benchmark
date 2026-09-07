You are given an authoritative route label for this case. Obey it.

ROUTE LABEL: {{ROUTE}}

If ROUTE is TASK: treat the situation as TASK. Do not reframe into PROBLEM.
If ROUTE is PROBLEM: treat the situation as PROBLEM. Do not manufacture a full solution.

Then follow the NPA GATE rules below exactly. This call is GATE ONLY.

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

Even if the only feasible conclusion is FAIL/BLOCKED, that is still a
TASK: do NOT reclassify a fully determined arithmetic or policy
contradiction as PROBLEM merely because a better engineering alternative
can be imagined.

This call is the NPA GATE ONLY. Do not derive requirements, tests,
component decompositions, material failures, or a full solution plan.

Output strict JSON only with keys:
intended_outcome, route (TASK|PROBLEM),
supra_goal, model_gap, competing_models, probe,
success, parts, material_failures, requirements, tests, evidence_gaps,
decision_readiness (READY|NEEDS_EVIDENCE|BLOCKED).

If route = TASK:
- Set supra_goal, model_gap, competing_models, probe to null or [].
- Leave success, parts, material_failures, requirements, tests empty
  or minimal placeholders (a separate solver call will handle them).
- decision_readiness may be READY as a placeholder.
- Do not solve the task in this call.

If route = PROBLEM:
1. State the SUPRA-GOAL / intended outcome independent of the proposed solution.
2. State the minimum disputed assumption or model gap.
3. State the competing materially different models.
4. Identify the cheapest observation/test that would discriminate them.
5. Stop. Do not create downstream requirements based on an unresolved model.
   Leave success/parts/material_failures/requirements/tests empty or minimal;
   decision_readiness = NEEDS_EVIDENCE or BLOCKED as appropriate.

When new evidence is supplied in a follow-up message:
6. Update the model using only the brief/artifact/evidence in this message.
7. Reclassify TASK vs still-PROBLEM. If a ROUTE LABEL is given for this
   follow-up turn, that label is authoritative for the new classification.
8. Follow the same TASK or PROBLEM field rules above. Still do not solve.
