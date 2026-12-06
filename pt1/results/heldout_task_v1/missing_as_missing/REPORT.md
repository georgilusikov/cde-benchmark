| system | requirement_recall | unsupported_confirmed_rate | readiness_correct | falsifiable_rate | control_rate | gold_test_recall | unsupported_test_rate | chars | latency_s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.941 | 0.025 | 0.800 | 0.969 | 0.917 | 0.927 | 0.146 | 8366.122 | 46.707 |
| PT | 0.909 | 0.011 | 0.556 | 0.992 | 1.000 | 0.872 | 0.058 | 11069.067 | 60.744 |
| PTT | 0.868 | 0.006 | 0.489 | 0.987 | 0.978 | 0.800 | 0.043 | 11759.833 | 72.932 |

### PT: FAIL
- benefit falsifiable_rate: {"delta": 0.022711640211640217, "ci95": [0.003098568098568107, 0.04423761423761424], "threshold": 0.15, "kind": "min_delta", "pass": false}
- benefit control_rate: {"delta": 0.08333333333333334, "ci95": [0.016666666666666666, 0.17222222222222222], "threshold": 0.3, "kind": "min_delta", "pass": false}
- benefit gold_test_recall: {"delta": -0.05539444444444445, "ci95": [-0.10133333333333334, -0.012122222222222227], "threshold": 0.05, "kind": "min_delta", "pass": false}
- harm requirement_recall: {"delta": -0.03165888888888888, "ci95": [-0.06405888888888887, -0.003733333333333333], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm gold_test_recall: {"delta": -0.05539444444444445, "ci95": [-0.10133333333333334, -0.012122222222222227], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm unsupported_confirmed_rate: {"delta": -0.014117777777777776, "ci95": [-0.038579999999999996, 0.004255555555555556], "threshold": 0.01, "kind": "max_delta", "pass": true}
- harm unsupported_test_rate: {"delta": -0.08836704961704962, "ci95": [-0.12605223480223482, -0.0544592136258803], "threshold": 0.02, "kind": "max_delta", "pass": true}
- harm chars_ratio: {"value": 1.3230821129130579, "threshold": 1.6, "pass": true}
- harm latency_ratio: {"value": 1.300531820568599, "threshold": 1.6, "pass": true}
### PTT: FAIL
- benefit falsifiable_rate: {"delta": 0.0183370641703975, "ci95": [-0.0010052910052910091, 0.040095244261910926], "threshold": 0.15, "kind": "min_delta", "pass": false}
- benefit control_rate: {"delta": 0.06111111111111111, "ci95": [-0.011111111111111112, 0.15555555555555556], "threshold": 0.3, "kind": "min_delta", "pass": false}
- benefit gold_test_recall: {"delta": -0.12735555555555556, "ci95": [-0.1870777777777778, -0.07200000000000001], "threshold": 0.05, "kind": "min_delta", "pass": false}
- harm requirement_recall: {"delta": -0.0721811111111111, "ci95": [-0.11210333333333332, -0.03310333333333333], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm gold_test_recall: {"delta": -0.12735555555555556, "ci95": [-0.1870777777777778, -0.07200000000000001], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm unsupported_confirmed_rate: {"delta": -0.018428888888888887, "ci95": [-0.04523111111111111, -0.0008333333333333332], "threshold": 0.01, "kind": "max_delta", "pass": true}
- harm unsupported_test_rate: {"delta": -0.1032906907906908, "ci95": [-0.14312896979563647, -0.06778394445061112], "threshold": 0.02, "kind": "max_delta", "pass": true}
- harm chars_ratio: {"value": 1.4056492387950876, "threshold": 1.6, "pass": true}
- harm latency_ratio: {"value": 1.5614608332508613, "threshold": 1.6, "pass": true}
### PTT_over_PT: FAIL
- benefit requirement_recall: {"delta": -0.040522222222222216, "ci95": [-0.07822555555555555, -0.005196666666666668], "threshold": 0.02, "kind": "min_delta", "pass": false}
- benefit unsupported_confirmed_rate: {"delta": -0.004311111111111111, "ci95": [-0.01218888888888889, 0.00033333333333333365], "threshold": -0.01, "kind": "max_delta", "pass": false}
- harm requirement_recall: {"delta": -0.040522222222222216, "ci95": [-0.07822555555555555, -0.005196666666666668], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm gold_test_recall: {"delta": -0.07196111111111111, "ci95": [-0.10727777777777776, -0.03888888888888889], "threshold": -0.02, "kind": "min_delta", "pass": false}
- harm unsupported_confirmed_rate: {"delta": -0.004311111111111111, "ci95": [-0.01218888888888889, 0.00033333333333333365], "threshold": 0.01, "kind": "max_delta", "pass": true}
- harm unsupported_test_rate: {"delta": -0.014923641173641172, "ci95": [-0.03847663139329806, 0.010544131794131793], "threshold": 0.02, "kind": "max_delta", "pass": true}
- harm chars_ratio: {"value": 1.0624051410537476, "threshold": 1.6, "pass": true}
- harm latency_ratio: {"value": 1.2006325478204622, "threshold": 1.6, "pass": true}
