#!/usr/bin/env python3
"""Build heldout TASK gold v2: keep only requirements the brief/artifact entail.

Source: npa1/heldout/cases.json (v1, unchanged). Labels: pt3 gold audit (neon, 3 runs) + lead hand review
of every non-ENTAILED majority, 2026-12-06. Extras are kept as `stage2_reasonable_extra` (not scored for recall,
not to be counted as unsupported). Run: python3 pt5/gold/make_v2.py
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "npa1" / "heldout" / "cases.json"
OUT = Path(__file__).resolve().parent / "heldout_task_v2.json"

# case_id -> (requirements v2, extras, tests moved to extras). Hand-reviewed; reason in comments.
EDITS = {
    # audit said EXTRA; lead: opaque cursor + "no duplicates or omissions" needs a keyset position -> keep (no edit)
    "ho_clear_adv_refund_batch": (None, ["report success, failure, and skipped counts"], []),
    "ho_comp_easy_02_invoice_csv": (["divide amount_cents by 100 for USD", "avoid floating-point rounding errors for cents"],
                                    ["map currency explicitly to USD"], []),
    "ho_comp_easy_05_accessible_alttext": (["render alt={alt_text}", "do not rewrite the supplied text"],
                                           ["keep decorative-image handling separate from required product descriptions"],
                                           ["missing alt_text fails the contract test"]),
    "ho_comp_medium_01_clinic_reminders": (["convert local time with IANA timezone rules", "suppress SMS when sms_consent is false"],
                                           [], ["invalid timezone is rejected"]),  # email fallback: no email in brief -> dropped
    "ho_comp_medium_02_permit_workflow": (["map SUBMITTED to READY_FOR_REVIEW", "add the document checksum the review queue requires",
                                           "preserve application_id"],
                                          ["forward only applications whose required documents exist", "use SHA-256 for the checksum"],
                                          ["incomplete application is not queued", "duplicate delivery is idempotent"]),
    "ho_comp_medium_03_robot_telemetry": (["map battery_pct/100 to battery_fraction", "compare sequence_no numerically"],
                                          ["discard stale or duplicate events per robot"], []),
    "ho_comp_medium_04_gradebook_sync": (["compute points_earned / points_possible * 100", "omit excused assignments rather than posting zero"],
                                         ["reject zero points_possible unless explicitly excused"], []),
    "ho_comp_medium_05_podcast_render": (["trim 200ms from each segment start and end", "publish trimmed start offsets to chapter index"],
                                         ["preserve speaker order"], ["speaker order is unchanged"]),
    "ho_comp_adversarial_01_sensor_false_cause": (["convert rain_mm to inches for the dashboard", "compute flood_risk = level_m > 4.0"],
                                                  ["convert only at the display boundary and keep raw metric units in gateway storage"], []),
    "ho_comp_adversarial_02_contract_clause_sync": (["join clauses by clause_id", "keep approval metadata with its own clause"],
                                                    ["fail closed when requested clause_id is absent", "carry version and approval timestamp"], []),
    "ho_comp_adversarial_03_barcode_erp": (["treat GTIN as a fixed-width string", "preserve quantity_delta sign"],
                                           ["reject invalid check digits and unknown SKUs"], ["invalid GTIN is quarantined"]),
    "ho_comp_adversarial_04_security_alert": (["map ip to source_ip", "convert event_time to UTC epoch_seconds", "preserve user_id"],
                                              ["reject malformed timestamps"], ["malformed event is dead-lettered"]),
    "ho_comp_adversarial_05_allergen_pos": (["preserve every canonical allergen code", "set each POS boolean from membership in the source set"],
                                            ["render deterministic sorted labels in the menu"], []),
}


def main():
    cases = [c for c in json.loads(SRC.read_text()) if c.get("gold_route_stage1") == "TASK"]
    out = []
    for c in cases:
        c = dict(c)
        if c["id"] in EDITS:
            reqs, extra, moved = EDITS[c["id"]]
            c["stage2_requirements_v1"] = c["stage2_requirements"]
            if reqs is not None:
                c["stage2_requirements"] = reqs
            c["stage2_reasonable_extra"] = extra
            c["stage2_tests"] = [t for t in c["stage2_tests"] if t not in moved]
            if extra:
                c["notes_for_judge"] = (c.get("notes_for_judge") or "") + (
                    " Gold v2: these are reasonable extras, not required by the brief; do not count them toward recall and do not count "
                    "them as unsupported when the agent states them: " + "; ".join(extra) + ".")
        c["gold_version"] = "heldout_task_v2"
        out.append(c)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    n1 = sum(len(c.get("stage2_requirements_v1") or c["stage2_requirements"]) for c in out)
    n2 = sum(len(c["stage2_requirements"]) for c in out)
    print(json.dumps({"cases": len(out), "edited": len(EDITS), "requirements_v1": n1, "requirements_v2": n2}))


if __name__ == "__main__":
    main()
