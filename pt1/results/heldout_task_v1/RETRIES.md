# PT-1 retries

Each errored row was retried exactly once (PREREGISTRATION: Integrity). Original errors are listed below.

## solver (raw_outputs.jsonl) — 43 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_accessibility_contrast | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_accessibility_contrast | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_accessibility_contrast | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_clear_adv_dispatch_cutoff | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_dispatch_cutoff | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_queue_circuit_breaker | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_checkout_copy | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_checkout_copy | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_checkout_copy | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_clear_easy_invoice_threshold | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_invoice_threshold | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_invoice_threshold | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_clear_medium_cursor_pagination | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_event_dedupe | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_sla_escalation | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | PTT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_04_security_alert | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_05_allergen_pos | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_comp_easy_01_lab_units | PTT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_02_invoice_csv | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_02_invoice_csv | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_04_irrigation_schedule | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_comp_medium_01_clinic_reminders | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_01_clinic_reminders | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_02_permit_workflow | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 5 rows still errored of 270.

## semantic (semantic_judgments.jsonl) — 12 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_queue_circuit_breaker | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |
| ho_clear_adv_queue_circuit_breaker | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_workflow_permissions | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_invoice_threshold | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_experiment_bucket | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_01_lab_units | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 1 rows still errored of 270.

## tests (test_judgments.jsonl) — 16 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_queue_circuit_breaker | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_queue_circuit_breaker | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_01_sensor_false_cause | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_02_invoice_csv | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_dispatch_cutoff | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_dispatch_cutoff | PT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_02_contract_clause_sync | PT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_01_lab_units | PT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | PTT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cold_chain | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_02_contract_clause_sync | PTT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_04_security_alert | PTT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 265.
