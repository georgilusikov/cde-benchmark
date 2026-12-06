# PT-1 retries

Each errored row was retried exactly once (PREREGISTRATION: Integrity). Original errors are listed below.

## solver (raw_outputs.jsonl) — 8 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_queue_circuit_breaker | RD | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_invoice_threshold | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_easy_pallet_capacity | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_cold_chain | RD | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_adversarial_02_contract_clause_sync | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_easy_03_museum_signage | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_01_clinic_reminders | RD | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_05_podcast_render | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 180.

## semantic (semantic_judgments.jsonl) — 4 errored rows retried once

| case_id | system | run | original error | retry result |
|---|---|---|---|---|
| ho_clear_adv_dispatch_cutoff | B5 | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_event_dedupe | B5 | 1 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_comp_medium_05_podcast_render | B5 | 3 | error: failed to start conversation: backend returned an empty conversation id | ok |
| ho_clear_medium_experiment_bucket | RD | 2 | error: failed to start conversation: backend returned an empty conversation id | ok |

After retry: 0 rows still errored of 180.
