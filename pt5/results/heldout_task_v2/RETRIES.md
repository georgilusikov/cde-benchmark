# PT-1 retries

Each errored row was retried exactly once (PREREGISTRATION: Integrity). Original errors are listed below.

## solver (raw_outputs.jsonl) — 7 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_dispatch_cutoff | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | RD | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_workflow_permissions | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_05_accessible_alttext | TF | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_02_permit_workflow | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | TF | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_05_podcast_render | TF | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 270.

## Dropped before judging (missing, not zero): 0 rows

## semantic (semantic_judgments.jsonl) — 6 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_comp_adversarial_01_sensor_false_cause | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_04_security_alert | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | RD | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_02_contract_clause_sync | RD | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | RD | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_03_robot_telemetry | RD | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 270.
