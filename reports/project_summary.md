# Automobile Insurance Pricing — Final Project Summary

Version 1.0 | Retrospective educational analysis

## Executive summary

This project estimates annual expected claim costs for French motor third-party liability policies. Six exposure-adjusted Poisson GLMs and two severity models were compared using validation data. A comprehensive model without BonusMalus (M4) and constant expected claim severity (S0) were selected before held-out evaluation. A model including BonusMalus (M5) was retained as a retrospective comparison, not a verified prospective pricing specification.

On 135,602 held-out policies, M4 improved mean Poisson deviance by 1.91% over a constant-rate benchmark. M5 improved it by 5.21%. M4 predicted 5,274.59 claims versus 5,277 observed and €12.145 million in losses versus €11.180 million observed. Risk segmentation was useful but calibration was uneven; severity estimation is the principal source of aggregate loss overprediction.

## 1. Data and preparation

| Metric | Raw | Final |
|---|---:|---:|
| Policies | 678,013 | 678,007 |
| Frequency claim count | 36,102 | 26,383 |
| Severity rows | 26,639 | 26,383 |
| Exposure-years | 358,499.45 | 358,358.81 |

195 severity rows from six unmatched policy IDs were excluded; 9,117 policy-level count discrepancies were reconciled by counting matched severity rows. Six high-count policies (61 claims) were removed from both datasets; exposure was capped at one year. Original count and exposure were preserved. These choices are assumptions inspired by the documented dataset treatment, not independently verified corrections. All reported reconciliation assertions passed.

Policy split: 542,405 development / 135,602 test policies, with 21,106 / 5,277 claims. Development was subdivided into 433,924 fitting and 108,481 validation policies (16,848 / 4,258 claims). EDA used the entire development partition, so the validation partition was not entirely blind to exploratory decisions.

## 2. Exploratory findings

Driver age had a nonlinear relationship with annual frequency, and sparse exposure caused unstable estimates at extreme ages. BonusMalus exhibited the strongest observed rate contrast among initially explored variables; the highest group had approximately 8.89 times the rate of group 50. Adding BonusMalus materially changed driver-age associations. The 18–20 relativity fell from 3.319 to 1.465 relative to ages 31–40. This is not a causal attribution.

![Adjusted and unadjusted age relativities](figures/adjusted_age_relativities.png)

Training claim severity was highly right-skewed: mean €2,302.54, median €1,172 and maximum €4,075,400.56. The largest 212 claims (approximately 1%) represented 39.46% of losses; the largest single claim represented 8.39%. Extreme claims were retained.

![Lorenz curve of claim amounts](figures/loss_concentration.png)

## 3. Model selection on validation data

| Model | Parameters | Fit AIC | Mean Poisson deviance | Fit Pearson dispersion |
|---|---:|---:|---:|---:|
| M0: Null | 1 | 141697.24 | 0.252850 | 1.716682 |
| M1: Age | 9 | 140901.78 | 0.250860 | 1.655809 |
| M2: BonusMalus | 8 | 137754.25 | 0.243721 | 1.650753 |
| M3: Age + BonusMalus | 16 | 137214.08 | 0.242565 | 1.676161 |
| M4: Full without BonusMalus | 56 | 139722.72 | 0.248165 | 1.677113 |
| M5: Full with BonusMalus | 63 | 136353.66 | 0.240538 | 1.708597 |

All six converged on 433,924 fitting policies. M4 uses grouped driver age, grouped vehicle age and power, vehicle brand and fuel, log density and region. M5 adds grouped BonusMalus. Area was omitted because of overlapping density information. M4 is the conservative choice given unknown BonusMalus timing; M5 is the lowest-deviance model. Persistent overdispersion is acknowledged.

| Severity model | Parameters | Validation mean Gamma deviance | Predicted mean severity | Actual/expected loss |
|---|---:|---:|---:|---:|
| S0: Constant | 1 | 1.535820 | €2,375.69 | 84.74% |
| S1: Gamma GLM | 17 | 1.624247 | €2,382.03 | 84.51% |

Actual mean validation severity was €2,013.07. S1 converged, but deviance increased by 5.76% relative to S0. S0 was selected. This does not establish that severity is homogeneous; it shows that the tested covariate model did not improve this validation loss.

## 4. Final pricing framework and test evaluation

The selected structures were refitted using all 542,405 development policies and 21,106 claims. The constant annual frequency benchmark was 0.0736169823, constant severity €2,302.54 and baseline annual pure premium €169.51.

For policy i, expected count = exposure × exp(linear predictor); annual pure premium = exp(linear predictor) × mean claim severity; expected policy loss = exposure × annual pure premium. The constant severity assumption is a modeling simplification.

| Test metric | M0 | M4 (primary) | M5 (retrospective) |
|---|---:|---:|---:|
| Mean Poisson deviance | 0.253443 | 0.248595 | 0.240235 |
| Improvement vs. M0 | — | 1.91% | 5.21% |
| Expected claims | 5275.293844 | 5274.587138 | 5267.458754 |
| Claims actual/expected | 1.000323 | 1.000457 | 1.001811 |
| Expected loss (€) | 12146548.83 | 12144921.61 | 12128508.26 |
| Loss actual/expected | 0.920449 | 0.920572 | 0.921818 |
| Annual expected pure premium (€) | 169.51 | 169.48 | 169.25 |

Actuals: 5,277 claims, €11,180,276.73 losses, 71,658.65 exposure-years (from calibration totals), annual pure premium €156.02. Observed test mean severity €2,118.68. M4 overpredicts losses by 8.63% relative to actuals; the aggregate claim count difference is only 2.41 claims. No adjustment was made using test outcomes.

### M4 risk-decile calibration

| Predicted risk decile | Actual annual loss (€) | Predicted annual loss (€) |
|---:|---:|---:|
| 1 | 58.31 | 95.50 |
| 2 | 81.75 | 117.67 |
| 3 | 112.73 | 131.10 |
| 4 | 115.88 | 143.22 |
| 5 | 178.51 | 155.13 |
| 6 | 173.12 | 168.13 |
| 7 | 198.67 | 182.93 |
| 8 | 158.67 | 201.40 |
| 9 | 214.49 | 228.75 |
| 10 | 319.95 | 315.90 |

![Final held-out calibration](figures/pure_premium_calibration.png)

Risk groups are based on predicted annual pure premium and contain approximately equal numbers of policies, not equal exposure. Group rates are exposure-weighted. Observed costs are 5.49 times higher in the top versus bottom group; the predicted ratio is 3.31. The pattern broadly supports risk segmentation but is not monotonic and shows overprediction in several groups. No formal uncertainty intervals were constructed for these loss deciles.

## 5. Limitations and conclusion

The selected mean model provides a defensible educational pricing benchmark but does not fully model claim-count dispersion, severity heterogeneity, or extreme-loss risk. Data reconstruction, exposure capping, unverified predictor timing, and possible repeat customers limit interpretation. Poisson deviance measures count prediction, not individual loss prediction; no claim is made that individual aggregate-loss deviance improved by 5.21%. The random held-out split is not a future-period backtest. More elaborate severity and count models are deferred, not required for completion.

The analysis demonstrates data reconciliation, exposure-aware statistical modeling, validation-based model selection, risk segmentation, and transparent communication of limitations.

Data: [OpenML frequency](https://www.openml.org/d/41214), [OpenML severity](https://www.openml.org/d/41215). Methodological reference: Wüthrich & Merz, *Statistical Foundations of Actuarial Learning and its Applications*, Appendix B ([DOI](https://doi.org/10.1007/978-3-031-12409-9_13)).

Source note: Results are transcribed from the supplied notebook outputs, with rounded display values; the local notebooks were not independently rerun for this report.
