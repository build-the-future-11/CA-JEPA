# External endpoint development benchmark

Every case is analyzable and joined to an immutable deposited image. Errors are averaged within analysis unit, then across units. Ridge residual uses nested leave-one-analysis-unit-out tuning.

| Task | Series | Units | Method | Cluster-balanced MAE (area pp) | 95% cluster bootstrap interval | Δ vs linear | Δ vs numerical ridge |
|---|---:|---:|---|---:|---:|---:|---:|
| huvec_0_8_to_12 | 25 | 17 | persistence | 2.8350 | [1.8872, 3.9093] | -0.1220 | +0.8070 |
| huvec_0_8_to_12 | 25 | 17 | linear | 2.9571 | [1.8181, 4.3952] | +0.0000 | +0.9290 |
| huvec_0_8_to_12 | 25 | 17 | linear_nonincreasing | 2.9262 | [1.7665, 4.4267] | -0.0308 | +0.8982 |
| huvec_0_8_to_12 | 25 | 17 | exponential_nonincreasing | 2.1076 | [1.3270, 2.9465] | -0.8495 | +0.0795 |
| huvec_0_8_to_12 | 25 | 17 | ridge_residual | 2.0280 | [1.2293, 2.8928] | -0.9290 | +0.0000 |
| huvec_0_8_to_12 | 25 | 17 | image_ridge_residual | 3.8089 | [2.4388, 5.4554] | +0.8518 | +1.7809 |
| huvec_0_8_12_to_24 | 15 | 11 | persistence | 5.2392 | [4.2963, 6.1503] | +2.0350 | +4.3628 |
| huvec_0_8_12_to_24 | 15 | 11 | linear | 3.2043 | [1.1686, 5.6273] | +0.0000 | +2.3279 |
| huvec_0_8_12_to_24 | 15 | 11 | linear_nonincreasing | 3.2043 | [1.1425, 5.6028] | +0.0000 | +2.3279 |
| huvec_0_8_12_to_24 | 15 | 11 | exponential_nonincreasing | 2.9693 | [1.8692, 4.1521] | -0.2350 | +2.0929 |
| huvec_0_8_12_to_24 | 15 | 11 | ridge_residual | 0.8764 | [0.3549, 1.5117] | -2.3279 | +0.0000 |
| huvec_0_8_12_to_24 | 15 | 11 | image_ridge_residual | 3.6024 | [2.1593, 5.2433] | +0.3981 | +2.7260 |
| skov3_0_24_to_48 | 6 | 6 | persistence | 8.3195 | [3.6623, 13.2878] | +4.1302 | +2.5175 |
| skov3_0_24_to_48 | 6 | 6 | linear | 4.1893 | [0.4888, 9.1010] | +0.0000 | -1.6126 |
| skov3_0_24_to_48 | 6 | 6 | linear_nonincreasing | 4.1893 | [0.4888, 9.1010] | +0.0000 | -1.6126 |
| skov3_0_24_to_48 | 6 | 6 | exponential_nonincreasing | 4.2907 | [1.6644, 6.9708] | +0.1014 | -1.5112 |
| skov3_0_24_to_48 | 6 | 6 | ridge_residual | 5.8020 | [1.7869, 10.3785] | +1.6126 | +0.0000 |
| skov3_0_24_to_48 | 6 | 6 | image_ridge_residual | 7.2238 | [3.6596, 11.0609] | +3.0345 | +1.4218 |

These are public-data development results, not an untouched test. Bootstrap intervals describe the observed analysis units and do not repair uncertain biological independence or small sample size.
