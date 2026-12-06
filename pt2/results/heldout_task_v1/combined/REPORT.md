| system | requirement_recall | unsupported_confirmed_rate | readiness_correct | falsifiable_rate | control_rate | gold_test_recall | unsupported_test_rate | chars | latency_s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.941 | 0.025 | 0.800 | 0.969 | 0.917 | 0.927 | 0.146 | 8366.122 | 46.707 |
| NEG | 0.944 | 0.005 | 0.800 | 0.995 | 1.000 | 0.910 | 0.100 | 9583.056 | 53.431 |
| OUT | 0.925 | 0.006 | 0.800 | 0.982 | 0.856 | 0.885 | 0.097 | 8158.556 | 48.390 |

### OUT: FAIL
- benefit requirement_recall: {"delta": -0.015222222222222222, "ci95": [-0.05055555555555555, 0.023777777777777773], "threshold": 0.02, "kind": "min_delta", "pass": false}
- benefit unsupported_confirmed_rate: {"delta": -0.01916111111111111, "ci95": [-0.04131777777777778, -0.0019766666666666665], "threshold": -0.01, "kind": "max_delta", "pass": true}
- benefit gold_test_recall: {"delta": -0.041633333333333335, "ci95": [-0.08330000000000001, -0.006522222222222222], "threshold": 0.05, "kind": "min_delta", "pass": false}
- harm requirement_recall: {"delta": -0.015222222222222222, "ci95": [-0.05055555555555555, 0.023777777777777773], "threshold": -0.02, "kind": "min_delta", "pass": true}
- harm gold_test_recall: {"delta": -0.041633333333333335, "ci95": [-0.08330000000000001, -0.006522222222222222], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm unsupported_confirmed_rate: {"delta": -0.01916111111111111, "ci95": [-0.04131777777777778, -0.0019766666666666665], "threshold": 0.01, "kind": "max_delta", "pass": true}
- harm unsupported_test_rate: {"delta": -0.0495637387304054, "ci95": [-0.08690991107657775, -0.014404700238033575], "threshold": 0.02, "kind": "max_delta", "pass": true}
- harm chars_ratio: {"value": 0.9751896205729191, "threshold": 1.6, "pass": true}
- harm latency_ratio: {"value": 1.0360248965012577, "threshold": 1.6, "pass": true}
### NEG: PASS
- benefit requirement_recall: {"delta": 0.003666666666666666, "ci95": [-0.027222222222222217, 0.03444444444444444], "threshold": 0.02, "kind": "min_delta", "pass": false}
- benefit unsupported_confirmed_rate: {"delta": -0.019836666666666666, "ci95": [-0.042166666666666665, -0.0023155555555555555], "threshold": -0.01, "kind": "max_delta", "pass": true}
- benefit gold_test_recall: {"delta": -0.01671111111111111, "ci95": [-0.05275555555555556, 0.014888888888888889], "threshold": 0.05, "kind": "min_delta", "pass": false}
- harm requirement_recall: {"delta": 0.003666666666666666, "ci95": [-0.027222222222222217, 0.03444444444444444], "threshold": -0.02, "kind": "min_delta", "pass": true}
- harm gold_test_recall: {"delta": -0.01671111111111111, "ci95": [-0.05275555555555556, 0.014888888888888889], "threshold": -0.02, "kind": "min_delta", "pass": true}
- harm unsupported_confirmed_rate: {"delta": -0.019836666666666666, "ci95": [-0.042166666666666665, -0.0023155555555555555], "threshold": 0.01, "kind": "max_delta", "pass": true}
- harm unsupported_test_rate: {"delta": -0.04624614582947916, "ci95": [-0.0841297899631233, -0.011863568530235196], "threshold": 0.02, "kind": "max_delta", "pass": true}
- harm chars_ratio: {"value": 1.145459664705937, "threshold": 1.6, "pass": true}
- harm latency_ratio: {"value": 1.1439540229530674, "threshold": 1.6, "pass": true}
