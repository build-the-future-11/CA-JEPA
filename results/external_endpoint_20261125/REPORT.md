# External numerical development benchmark

Every case is analyzable and joined to an immutable deposited image. Errors are averaged within analysis unit, then across units. Ridge residual uses nested leave-one-analysis-unit-out tuning.

| Task | Series | Units | Method | Cluster-balanced MAE (area pp) | 95% cluster bootstrap interval | Δ vs linear |
|---|---:|---:|---|---:|---:|---:|
| huvec_0_8_to_12 | 25 | 17 | persistence | 2.8350 | [1.8872, 3.9093] | -0.1220 |
| huvec_0_8_to_12 | 25 | 17 | linear | 2.9571 | [1.7656, 4.3849] | +0.0000 |
| huvec_0_8_to_12 | 25 | 17 | linear_nonincreasing | 2.9262 | [1.7638, 4.3758] | -0.0308 |
| huvec_0_8_to_12 | 25 | 17 | exponential_nonincreasing | 2.1076 | [1.3332, 2.9390] | -0.8495 |
| huvec_0_8_to_12 | 25 | 17 | ridge_residual | 2.0280 | [1.2336, 2.8689] | -0.9290 |
| huvec_0_8_12_to_24 | 15 | 11 | persistence | 5.2392 | [4.2963, 6.1503] | +2.0350 |
| huvec_0_8_12_to_24 | 15 | 11 | linear | 3.2043 | [1.1280, 5.6483] | +0.0000 |
| huvec_0_8_12_to_24 | 15 | 11 | linear_nonincreasing | 3.2043 | [1.1211, 5.6453] | +0.0000 |
| huvec_0_8_12_to_24 | 15 | 11 | exponential_nonincreasing | 2.9693 | [1.8719, 4.1603] | -0.2350 |
| huvec_0_8_12_to_24 | 15 | 11 | ridge_residual | 0.8764 | [0.3378, 1.5263] | -2.3279 |
| skov3_0_24_to_48 | 6 | 6 | persistence | 8.3195 | [3.6623, 13.2878] | +4.1302 |
| skov3_0_24_to_48 | 6 | 6 | linear | 4.1893 | [0.4888, 8.6792] | +0.0000 |
| skov3_0_24_to_48 | 6 | 6 | linear_nonincreasing | 4.1893 | [0.4888, 8.9345] | +0.0000 |
| skov3_0_24_to_48 | 6 | 6 | exponential_nonincreasing | 4.2907 | [1.6596, 6.9757] | +0.1014 |
| skov3_0_24_to_48 | 6 | 6 | ridge_residual | 5.8020 | [1.7869, 10.3139] | +1.6126 |

These are public-data development results, not an untouched test. Bootstrap intervals describe the observed analysis units and do not repair uncertain biological independence or small sample size.
