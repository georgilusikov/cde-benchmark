# PT-1 retries

Each errored row was retried exactly once (PREREGISTRATION: Integrity). Original errors are listed below.

## solver (raw_outputs.jsonl) — 11 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_queue_circuit_breaker | NEG | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_experiment_bucket | OUT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_sla_escalation | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_04_irrigation_schedule | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_04_irrigation_schedule | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_01_clinic_reminders | OUT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_03_robot_telemetry | OUT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_03_robot_telemetry | OUT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_05_podcast_render | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 180.

## semantic (semantic_judgments.jsonl) — 10 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_refund_batch | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_experiment_bucket | NEG | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_04_security_alert | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_01_lab_units | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_02_invoice_csv | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_accessibility_contrast | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_01_sensor_false_cause | OUT | 2 | error: failed to start conversation: backend returned an empty conversation id | ERROR: error: failed to start conversation: backend returned an empty conversation id |

After retry: 1 rows still errored of 180.

## tests (test_judgments.jsonl) — 10 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_easy_webhook_retry | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_01_sensor_false_cause | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_04_security_alert | NEG | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_experiment_bucket | OUT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_01_sensor_false_cause | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_01_lab_units | OUT | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | OUT | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_01_clinic_reminders | OUT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_02_permit_workflow | OUT | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 180.
