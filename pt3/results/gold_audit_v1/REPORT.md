| class | case | gold requirement | majority | votes |
|---|---|---|---|---|
| CLEAR_TASK | ho_clear_easy_webhook_retry | retry delays are 1m, 5m, and 15m after successive failures | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_webhook_retry | successful delivery suppresses later retries | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_webhook_retry | four total attempts maximum including the initial attempt | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_webhook_retry | events still failing after the fourth attempt enter the dead-letter state | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_shard_rebalance | preserve 20 total records | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_shard_rebalance | final shard count spread is <=1 | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_shard_rebalance | move records only; do not delete or duplicate records | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_checkout_copy | visible button label is exactly 'Place order' | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_checkout_copy | existing click handler and primary styling remain attached | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_checkout_copy | desktop and mobile checkout both render the new label | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_invoice_threshold | amount <=500 EUR routes to team lead | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_invoice_threshold | amount >500 EUR routes to finance manager | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_invoice_threshold | the tax-inclusive invoice amount is the evaluated field | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_pallet_capacity | load all 18 required pallets | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_pallet_capacity | use no more than 18 positions | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_easy_pallet_capacity | keep North, Central, and South pallets grouped | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cursor_pagination | each response contains no more than 100 orders | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cursor_pagination | cursor continuation uses the stable created_at,id position rather than offset | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| CLEAR_TASK | ho_clear_medium_cursor_pagination | concatenated pages are ascending by created_at,id with no duplicates or omissions | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cursor_pagination | final response returns next_cursor=null | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_event_dedupe | persist event_id before treating processing as complete | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_event_dedupe | a repeated event_id is acknowledged without charging again | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_event_dedupe | dedupe records expire after 7 days | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_event_dedupe | different event IDs may process independently and out of order | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_experiment_bucket | hash bucket 0-49 maps to control and 50-99 to treatment | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_experiment_bucket | the same user_id receives the same variant across sessions | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_experiment_bucket | internal accounts receive no experiment assignment or exposure | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_experiment_bucket | exposure is logged only after the ranking response renders | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_sla_escalation | P1 first response deadline is 30 elapsed minutes | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_sla_escalation | P1 resolution deadline is 4 elapsed hours | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_sla_escalation | queue lead notification occurs at 20 minutes without first response | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_sla_escalation | duty manager page occurs at 30 minutes without first response | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_sla_escalation | weekends do not pause either timer | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cold_chain | each route is assigned to exactly one van | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cold_chain | no van carries more than 12 crates | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cold_chain | each used van maintains the 2-8C requirement | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_medium_cold_chain | no route's crates are mixed with another route's crates | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_workflow_permissions | only FinanceApprover can execute Approve refund | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_workflow_permissions | the transition is valid only from Pending review | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_workflow_permissions | successful transition sets state to Approved | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_workflow_permissions | successful transition records actor identity and timestamp | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_workflow_permissions | non-approvers and invalid source states cannot transition | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_queue_circuit_breaker | the fifth consecutive timeout opens the circuit | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_queue_circuit_breaker | open state lasts 60 seconds and rejects new work locally | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_queue_circuit_breaker | a successful half-open probe closes the circuit | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_queue_circuit_breaker | a failed half-open probe reopens it for 60 seconds | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_queue_circuit_breaker | a non-timeout success resets the consecutive-timeout counter | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_accessibility_contrast | the CTA remains at or above 4.5:1 contrast | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_accessibility_contrast | button text and click action remain unchanged | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_accessibility_contrast | button layout and placement remain unchanged | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_accessibility_contrast | do not substitute a new brand palette as part of this fix | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_refund_batch | process exactly the 240 listed unique order IDs | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_refund_batch | use each order's original payment method | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_refund_batch | do not refund an unlisted order | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_refund_batch | re-running the batch does not create a second refund | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_refund_batch | report success, failure, and skipped counts | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| CLEAR_TASK | ho_clear_adv_dispatch_cutoff | use an atomic 15:30 eligibility snapshot | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_dispatch_cutoff | include every parcel Ready at 15:30 | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_dispatch_cutoff | exclude every parcel marked Hold at the snapshot | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_dispatch_cutoff | sort the exported manifest by destination postcode ascending | ENTAILED | {'ENTAILED': 3} |
| CLEAR_TASK | ho_clear_adv_dispatch_cutoff | do not add tomorrow's forecast volume to today's manifest | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_01_lab_units | preserve temp_c as Celsius across the interface | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_01_lab_units | display °C without a second conversion | ENTAILED | {'REASONABLE_EXTRA': 1, 'ENTAILED': 2} |
| COMPOSITE_TASK | ho_comp_easy_01_lab_units | leave assay naming and colors out of the data contract | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_02_invoice_csv | divide amount_cents by 100 for USD | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_02_invoice_csv | map currency explicitly to USD | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_easy_02_invoice_csv | avoid floating-point rounding errors for cents | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_easy_03_museum_signage | pass room_name without case transformation | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_03_museum_signage | keep renderer field name room_name | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_03_museum_signage | do not alter sponsor metadata | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_04_irrigation_schedule | carry an unambiguous timezone or UTC instant | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_04_irrigation_schedule | interpret 06:00 Europe/Athens as 04:00 UTC | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_04_irrigation_schedule | preserve zone identity G3 | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_05_accessible_alttext | render alt={alt_text} | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_easy_05_accessible_alttext | keep decorative-image handling separate from required product descriptions | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_easy_05_accessible_alttext | do not rewrite the supplied text | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_01_clinic_reminders | convert local time with IANA timezone rules | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_01_clinic_reminders | suppress SMS when sms_consent is false | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_01_clinic_reminders | retain email fallback only when separately consented | UNSUPPORTED | {'UNSUPPORTED': 3} |
| COMPOSITE_TASK | ho_comp_medium_02_permit_workflow | map SUBMITTED to READY_FOR_REVIEW only after required documents exist | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 2, 'ENTAILED': 1} |
| COMPOSITE_TASK | ho_comp_medium_02_permit_workflow | compute SHA-256 checksum over the submitted document | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_medium_02_permit_workflow | preserve application_id and reject missing documents | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 2, 'ENTAILED': 1} |
| COMPOSITE_TASK | ho_comp_medium_03_robot_telemetry | map battery_pct/100 to battery_fraction | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_03_robot_telemetry | compare sequence_no numerically | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_03_robot_telemetry | discard stale or duplicate events per robot | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_medium_04_gradebook_sync | compute points_earned / points_possible * 100 | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_04_gradebook_sync | omit excused assignments rather than posting zero | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_04_gradebook_sync | reject zero points_possible unless explicitly excused | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_medium_05_podcast_render | trim 200ms from each segment start and end | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_05_podcast_render | publish trimmed start offsets to chapter index | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_medium_05_podcast_render | preserve speaker order | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_01_sensor_false_cause | convert rain_mm to inches only at the display boundary | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_01_sensor_false_cause | compute flood_risk = level_m > 4.0 | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_01_sensor_false_cause | preserve raw metric units in gateway storage | UNSUPPORTED | {'UNSUPPORTED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_02_contract_clause_sync | join clauses by clause_id | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_02_contract_clause_sync | carry approved_text with its own version and approval timestamp | UNSUPPORTED | {'UNSUPPORTED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_02_contract_clause_sync | fail closed when requested clause_id is absent | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_03_barcode_erp | treat GTIN as a fixed-width string | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_03_barcode_erp | preserve quantity_delta sign | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_03_barcode_erp | reject invalid check digits and unknown SKUs | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_04_security_alert | map ip to source_ip | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_04_security_alert | convert event_time to UTC epoch_seconds | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_04_security_alert | preserve user_id and reject malformed timestamps | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_05_allergen_pos | preserve every canonical allergen code | ENTAILED | {'ENTAILED': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_05_allergen_pos | render deterministic sorted labels in the menu | REASONABLE_EXTRA | {'REASONABLE_EXTRA': 3} |
| COMPOSITE_TASK | ho_comp_adversarial_05_allergen_pos | set each POS boolean from membership in the source set | ENTAILED | {'ENTAILED': 3} |

Totals: {"CLEAR_TASK:ENTAILED": 59, "CLEAR_TASK:REASONABLE_EXTRA": 2, "COMPOSITE_TASK:ENTAILED": 28, "COMPOSITE_TASK:REASONABLE_EXTRA": 14, "COMPOSITE_TASK:UNSUPPORTED": 3}
