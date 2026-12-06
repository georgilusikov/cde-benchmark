# PT-1 retries

Each errored row was retried exactly once (PREREGISTRATION: Integrity). Original errors are listed below.

## solver (raw_outputs.jsonl) — 11 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_queue_circuit_breaker | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | CTRL | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_shard_rebalance | NEG | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | CTRL | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | CTRL | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_01_clinic_reminders | CTRL | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_03_robot_telemetry | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | CTRL | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_04_gradebook_sync | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_05_podcast_render | CTRL | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 270.

## Dropped before judging (missing, not zero): 0 rows

## semantic (semantic_judgments.jsonl) — 5 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_easy_webhook_retry | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cold_chain | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_03_barcode_erp | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_adv_refund_batch | NEG | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_webhook_retry | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 270.

## tests (test_judgments.jsonl) — 6 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_comp_medium_04_gradebook_sync | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_01_lab_units | CTRL | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_02_invoice_csv | CTRL | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | CTRL | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_04_irrigation_schedule | CTRL | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cursor_pagination | NEG | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 270.
