# Automobile Insurance Pricing — Actuarial Study Notes

**Project:** `automobile-insurance-pricing`  
**Status:** Version 1.0 study companion, consolidated through final held-out evaluation.  
**Purpose:** Preserve the mathematics, decisions, and findings separately from the executable notebooks. This is not a final model report.

All empirical results below come from the project outputs supplied in the conversation. Values are rounded for readability. The final frequency, severity and held-out results are included below. The original notebooks and repository were not directly inspected for this consolidation.

## 1. Business problem and data

Estimate the annual expected claim cost (pure premium) of a French motor third-party liability policy using policy and vehicle characteristics. The pure premium excludes expenses, profit, taxes, trend adjustments, and other commercial premium loadings.

**Data sources:** OpenML [freMTPL2freq (41214)](https://www.openml.org/d/41214) and [freMTPL2sev (41215)](https://www.openml.org/d/41215). The policy-level frequency table has one row per policy; the claim-level severity table can have multiple rows per policy. `IDpol` links them.

| Variable | Meaning / modeling role |
|---|---|
| IDpol | Policy identifier; join key, never a predictor |
| ClaimNb | Original reported claim count |
| Exposure | Time insured, in years; exposure offset in frequency GLM |
| DrivAge | Driver age |
| BonusMalus | Insurance experience-related rating coefficient; timing not established |
| VehAge, VehPower | Vehicle age and power category |
| VehBrand, VehGas | Vehicle brand group and fuel type |
| Area, Density, Region | Geographic characteristics |
| ClaimAmount | Individual recorded claim amount |

### Data reconciliation and cleaning

| Metric | Raw / reported | Reconciled | Modeling portfolio |
|---|---:|---:|---:|
| Policies | 678,013 | 678,013 | 678,007 |
| Frequency claim count | 36,102 | 26,444 | 26,383 |
| Severity records | 26,639 | 26,444 | 26,383 |
| Exposure-years | 358,499.45 | 358,499.45 | 358,358.81 |
| Claims per 100 exposure-years | 10.0703 | 7.3763 | 7.3622 |

The raw tables contained no null values. Policy IDs in frequency were unique and integer-valued, despite being stored as floats. There were 195 orphan severity records associated with six IDs. There were 9,117 policy-level count discrepancies: 9,116 policies with reported claims but no matched severity records, and one with two reported claims but one severity record. The total discrepancy was 9,658 claims; 8,851 of the 9,117 mismatched policies had IDs at or below 24,500.

**Treatment:** Exclude unmatched severity records; reconstruct counts from matched severity rows; aggregate claim amounts by policy; retain original reported counts; assign zero reconstructed claims and zero observed aggregate loss when no matched record exists. The reconstruction assumes that matched claim records are preferable to the original counts; this is not independently established for every policy. Earlier discussion identified Wüthrich and Merz, *Statistical Foundations of Actuarial Learning and its Applications*, Appendix B, as the methodological reference. Methodological reference ([DOI](https://doi.org/10.1007/978-3-031-12409-9_13)).

Six policies with more than five reconstructed claims (61 claims in total) were excluded from both tables. They had unusually high annualized rates and similar driver and vehicle characteristics; their true status is unknown. Exposure was capped at one year (1,224 policies originally above one; 139.34 excess exposure-years). Original exposure was preserved. These are baseline modeling choices, not proof of erroneous observations.

**Validation:** All assertions passed: policy ID uniqueness, positive capped exposure, maximum reconstructed count of five, matching aggregate claim counts and losses across tables, and valid severity-policy links.

**Saved files:** `data/processed/frequency_reconciled.csv`, `severity_matched.csv`, `frequency_model.csv`, `severity_model.csv`. Keep the source CSVs unchanged and excluded from GitHub as configured.

## 2. Train, validation, and test partition

Policy-level random split (`random_state=42`, 20% test), followed by a second split of training (`random_state=43`, 20% validation).

| Partition | Policies | Purpose |
|---|---:|---|
| Fitting (`freq_fit`) | 433,924 | Estimate coefficients |
| Validation (`freq_val`) | 108,481 | Compare candidate models |
| Test (`freq_test`) | 135,602 | Final evaluation after choices are fixed |

Original training: 542,405 policies and 21,106 matched claims; test: 5,277 claims. Fitting and validation counts are 16,848 and 4,258, respectively. Assign severity rows by policy ID to the same partitions; never split individual claims independently. Exploratory analysis used the entire original training partition before the validation subset was separated, and basic QA used the full portfolio. The test set was evaluated after model selection and was not used to tune the models in the supplied results. A random policy split does not establish future-period performance or prevent overlap of unidentified repeat customers.

## 3. Frequency EDA and actuarial interpretation

For an exposure group G, the observed annual rate is

$$\widehat\lambda_G=\frac{\sum_{i\in G}N_i}{\sum_{i\in G}e_i}.$$

This is an exposure-weighted rate, not the proportion of policies with a claim. Under independent Poisson counts with fixed exposure, $\operatorname{Var}(\widehat\lambda)=\lambda/e$ and $SE=\sqrt{\lambda/e}$. Smaller exposure produces more sampling variability. Exact 95% Poisson intervals for observed count $n$ and exposure $e$ use $\chi^2_{2n,0.025}/(2e)$ and $\chi^2_{2(n+1),0.975}/(2e)$, with lower bound zero when $n=0$. They are pointwise and depend on the Poisson assumptions.

### Key observed findings (original training partition)

- Driver age: age 18 rate 0.2902 versus age 30 rate 0.0705 (about 4.12 times as large). Above age 85 exposure declines sharply; age 100 has just 1.73 exposure-years and zero claims. Zero observed claims do not establish zero underlying risk. Grouping ages stabilizes sparse estimates at the cost of within-group information.
- BonusMalus: group 50 has a rate of 0.051645 and about 62.8% of training exposure; group 121+ has a rate of 0.459329 (about 8.89 times the group-50 rate). Timing must be established before prospective use to avoid target leakage.
- Vehicle age: the rate peaks around the 7–10-year group (0.081372) and falls to 0.042518 for vehicles 21+. This is an association, not evidence that older vehicles are inherently safer; mileage is not measured by time exposure.
- Vehicle power: modest positive association, not strictly monotone. High power categories have relatively sparse exposure.
- Brand and fuel: brand-specific differences; diesel 0.078789 versus regular fuel 0.068914. Potential confounding remains.
- Geography: Area A rate 0.054116 versus E 0.095978. Population density increases across Area A–F with almost nonoverlapping ranges (some shared boundaries). Initial model uses log density and excludes Area to reduce overlapping information. Region has variable exposure and precision.
- Density need not be normally distributed for a GLM. The log transform is intended to model the functional relationship parsimoniously, not to satisfy a predictor-normality assumption.

### Confounding and the bias–variance tradeoff

Age and BonusMalus are strongly associated: only 6.54% of exposure for ages 18–20 has BonusMalus 50, versus 75.85% for ages 41–50. The exposure-weighted identity is $\widehat\lambda(a)=\sum_b w_{b\mid a}\widehat\lambda(a,b)$, where $w_{b\mid a}$ is the exposure share. Marginal rates combine differences in conditional rates and the composition of groups. Multivariable regression can adjust associations, but cannot establish causation by itself. Correlated predictors are not automatically redundant; compare their predictive value on validation data.

## 4. Severity EDA and pure premium

Training severity summary: 21,106 claims, EUR 48,597,304.17 total observed losses, mean EUR 2,302.54, median EUR 1,172, standard deviation EUR 32,465.09, sample skewness 101.42, excess kurtosis 12,043.44. Maximum claim EUR 4,075,400.56 (8.39% of losses). These sample moments are highly sensitive to extremes; they do not prove a specific population tail distribution or infinite moments.

| Largest claims (rounded up) | Number | Share of losses |
|---|---:|---:|
| 0.1% | 22 | 23.74% |
| 0.5% | 106 | 34.55% |
| 1% | 212 | 39.46% |
| 5% | 1,056 | 53.14% |
| 10% | 2,111 | 60.81% |

The log histogram shows a pronounced spike around EUR 1,170–1,200. The precise cause has not been independently established. The Lorenz curve (smallest claims first) demonstrates the concentration of losses. Retain positive extreme losses in the baseline; do not remove them solely for being large. Gamma and lognormal models are candidates, not guaranteed distributional fits.

For aggregate loss $S_i=\sum_{j=1}^{N_i}Y_{ij}$, if conditional expected severity per claim is $m_i$ regardless of claim count, then

$$E[S_i\mid x_i,e_i]=e_i\lambda_i m_i.$$

Annual pure premium is $\lambda_i m_i$. For a single policy period, multiply by exposure. The empirical portfolio benchmark follows the identity

$$\frac{\text{claims}}{\text{exposure}}\frac{\text{losses}}{\text{claims}}=\frac{\text{losses}}{\text{exposure}}.$$

Original training benchmark: 21,106 claims / 286,700.15 exposure-years = 0.07362; mean severity EUR 2,302.54; pure premium approximately EUR 169.51 per exposure-year. Recompute the benchmark on the fitting partition for fair validation comparisons; the original-training benchmark is descriptive, not a fitting-only baseline.

## 5. Poisson GLM mathematics

For policy $i$ with count $N_i$, exposure $e_i$, and covariates $x_i$ (including an intercept), assume conditional independence and

$$N_i\mid x_i,e_i\sim\operatorname{Poisson}(\mu_i),\quad \mu_i=e_i\lambda_i,\quad \log(\mu_i)=\log(e_i)+x_i^\top\beta.$$

The log exposure is an **offset**, whose coefficient is fixed to one. A change in exposure scales expected claim count proportionally, holding the annual rate fixed. For Poisson probability calculations, $P(N=0)=e^{-\mu}$ and $P(N\ge1)=1-e^{-\mu}$; an expected count is not itself a probability.

The conditional log-likelihood is

$$\ell(\beta)=\sum_i\left[n_i(\log e_i+x_i^\top\beta)-e_i\exp(x_i^\top\beta)-\log(n_i!)\right].$$

Differentiation gives the score and Hessian:

$$\nabla\ell=X^\top(y-\mu),\qquad \nabla^2\ell=-X^\top W X,\quad W=\operatorname{diag}(\mu_i).$$

The Hessian is negative semidefinite; with full column rank and positive means it is negative definite. IRLS (iteratively reweighted least squares) estimates coefficients numerically. In the intercept-only case the score equation simplifies to

$$\widehat\lambda=e^{\widehat\beta_0}=\frac{\sum_i n_i}{\sum_i e_i}.$$

For a categorical-only model with a separate rate per group, differentiate the group log-likelihood with respect to its rate to obtain $\widehat\lambda_g=\sum_{i\in g}n_i/\sum_{i\in g}e_i$. For groups with zero claims the rate MLE is at the boundary, rather than a finite log coefficient. The project verified both the null model and age-group identities numerically to floating-point precision.

A categorical coefficient exponentiates to a rate ratio relative to its reference group, holding other modeled features fixed. The exponentiated intercept is a base rate, not a relativity. If the model contains $\beta_d\log(d)$, multiplying density by $c$ multiplies the modeled rate by $c^{\beta_d}$.

### Completed frequency model results

| Model | Parameters | Fit AIC | Validation mean Poisson deviance | Fit Pearson dispersion | Validation predicted claims |
|---|---:|---:|---:|---:|---:|
| M0: Null | 1 | 141,697.24 | 0.252850 | 1.716682 | 4,211.40 |
| M1: Driver age | 9 | 140,901.78 | 0.250860 | 1.655809 | 4,214.49 |
| M2: BonusMalus | 8 | 137,754.25 | 0.243721 | 1.650753 | 4,204.49 |
| M3: Age + BonusMalus | 16 | 137,214.08 | 0.242565 | 1.676161 | 4,200.95 |
| M4: Full without BonusMalus | 56 | 139,722.72 | 0.248165 | 1.677113 | 4,213.96 |
| M5: Full with BonusMalus | 63 | 136,353.66 | 0.240538 | 1.708597 | 4,198.60 |

Actual validation claims: 4,258. M3 reduces validation mean deviance by approximately 4.07% compared with M0 and 0.47% compared with M2. Its aggregate actual-to-expected ratio is 1.01358; it underpredicts aggregate claims by approximately 1.34%. These results concern validation data, not final test performance. The fitted null annual rate is 0.0734544398 (intercept -2.61108993).

### Adjusted age relativities (reference: 31–40)

| Age group | Age only | Age + BonusMalus |
|---|---:|---:|
| 18–20 | 3.319 | 1.465 |
| 21–25 | 1.902 | 0.988 |
| 26–30 | 1.160 | 0.795 |
| 31–40 | 1.000 | 1.000 |
| 41–50 | 1.112 | 1.454 |
| 51–60 | 0.992 | 1.383 |
| 61–70 | 0.888 | 1.284 |
| 71–80 | 0.870 | 1.306 |
| 81+ | 0.882 | 1.257 |

The age 18–20 relativity drops 55.86% after adjustment. The 71–80 group changes from 13.0% below to 30.6% above the reference. These are changes in modeled associations, not causal percentages of risk explained. M3 base annual rate is approximately 0.03933 (age 31–40, BonusMalus 50). The model assumes multiplicative effects with no interaction.

### Evaluation and overdispersion

- AIC: $2k-2\ell(\widehat\beta)$. Compare likelihood models fit to the same observations and response.
- Mean Poisson deviance: $2n^{-1}\sum_i[n_i\log(n_i/\widehat\mu_i)-(n_i-\widehat\mu_i)]$, with the zero-count log term equal to zero. Lower is better on identical validation observations.
- A/E ratio: total actual claims divided by total expected claims. Near one indicates aggregate calibration, not necessarily good risk segmentation.
- Pearson dispersion: $\widehat\phi=\sum_i(n_i-\widehat\mu_i)^2/\widehat\mu_i\,/\,(n-k)$ for a full-rank design. M0–M5 have values around 1.65–1.72, suggesting variance misspecification or influential observations. Standard nonrobust Poisson inference is provisional. Improved mean predictions need not improve dispersion.
- Law of total variance: for $N\mid\Lambda\sim\operatorname{Poisson}(\Lambda)$, $\operatorname{Var}(N)=E[\Lambda]+\operatorname{Var}(\Lambda)$. Unobserved heterogeneity can produce marginal overdispersion. Short exposures can generate large Pearson residuals when a claim occurs; that alone does not prove the model is misspecified.

## 6. Final model selection and held-out evaluation

M4 includes categorical driver age, vehicle age, vehicle power, brand, fuel, region and log density. M5 adds categorical BonusMalus. M5 achieved 4.87% lower validation Poisson deviance than M0; M4 achieved 1.85%. All six models converged. M4 was selected as primary because BonusMalus timing was unknown; M5 is a retrospective comparison. In M5 the log-density coefficient was 0.0701: doubling density multiplies frequency by $2^{0.0701}$ (about 1.050). This is a conditional association, not a causal effect.

### Gamma severity GLM

The severity response is an individual positive claim amount $Y$, not an annual loss. Under the Gamma GLM with log link, $E[Y\mid x]=m(x)=\exp(x^\top\gamma)$ and $\operatorname{Var}(Y\mid x)=\phi m(x)^2$. Unlike frequency, no exposure offset is needed. A common parameterization uses shape $1/\phi$ and scale $\phi m$. The Gamma unit deviance for positive $y,m$ is $2[y/m-1-\log(y/m)]$. It compares predicted means on the claim-level validation set. A constant-mean benchmark is the arithmetic sample mean. For a Gamma log-link model with constant shape and an intercept only, the likelihood score also yields this mean.

| Severity model | Parameters | Validation Gamma deviance | Predicted mean | Loss A/E |
|---|---:|---:|---:|---:|
| S0: Constant | 1 | 1.535820 | EUR 2,375.69 | 0.847362 |
| S1: Gamma GLM | 17 | 1.624247 | EUR 2,382.03 | 0.845108 |

Fitting claims: 16,848; validation claims: 4,258. Actual validation mean EUR 2,013.07. S1 used grouped driver and vehicle ages, fuel type and log density; it converged with estimated dispersion 23.417 but increased validation deviance by 5.76%. The age 18–20 severity coefficient 2.1382 implied a relativity of about 8.48; extreme-loss sensitivity is a possible explanation, not a verified cause. Constant severity was selected on validation evidence.

### Final refitting and pricing

After selection, both M4 and M5 were refit on all 542,405 training policies. S0 was recomputed on 21,106 training claims (EUR 48,597,304.17 / 21,106 = EUR 2,302.54). The constant annual frequency benchmark was 0.0736169823154; benchmark annual pure premium EUR 169.50568. With constant severity, annual premiums differ only through predicted frequency. Expected policy-period losses equal annual pure premium times exposure. To predict an annual frequency from the GLM, set the log exposure offset to zero; do not multiply by exposure twice.

| Held-out metric | M0 | M4 primary | M5 retrospective |
|---|---:|---:|---:|
| Mean Poisson deviance | 0.253443 | 0.248595 | 0.240235 |
| Improvement vs. M0 | — | 1.91% | 5.21% |
| Expected claims | 5275.293844 | 5274.587138 | 5267.458754 |
| Claim A/E | 1.000323 | 1.000457 | 1.001811 |
| Expected losses (EUR) | 12146548.83 | 12144921.61 | 12128508.26 |
| Loss A/E | 0.920449 | 0.920572 | 0.921818 |
| Expected annual pure premium (EUR) | 169.51 | 169.48 | 169.25 |

Test actuals: 135,602 policies, 5,277 claims, EUR 11,180,276.73 losses, 71,658.65 exposure-years, EUR 156.02 annual loss per exposure-year and EUR 2,118.68 mean severity. M4 predicted aggregate losses 8.63% above actuals (relative to actual loss); nearly all discrepancy arises from mean severity rather than aggregate count. A/E below one indicates overprediction. Do not use test outcomes to recalibrate these models.

The M4 risk-decile plot shows broadly increasing observed annual losses, from EUR 58.31 in the lowest decile to EUR 319.95 in the highest (5.49 times). Predictions span EUR 95.50 to EUR 315.90 (3.31 times). Deciles contain roughly equal policy counts, not exposure; observed and predicted group rates use total loss divided by total exposure. Some groups are overpredicted and the observed pattern is not monotone. Risk segmentation is useful, calibration imperfect. Poisson deviance evaluates count forecasts and does not establish improvement in aggregate-loss deviance. See [the final report](project_summary.md) for the full decile table and figure.

### Lessons and deferred research

The mean model and variance model are distinct: M5 improved predictive count deviance while Pearson dispersion remained high. Constant severity won validation despite the Gamma model's in-sample coefficient estimates. A simple benchmark can be preferred on out-of-sample evidence. Negative Binomial, robust inference, alternative severity distributions, and tail modeling are optional extensions, not unfinished requirements. The model has not been validated for future underwriting or commercial use.

## 7. Repository organization and review

Keep the existing repository and avoid rewriting working code solely for aesthetics. Add headings and remove accidental duplicate outputs as time allows. Suggested final layout:

```
automobile-insurance-pricing/
├── README.md
├── environment.yml
├── .gitignore
├── data/
│   ├── raw/                       # local, ignored
│   └── processed/                 # local, ignored
├── scripts/download_data.py
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_frequency_model.ipynb
│   ├── 03_severity_model.ipynb
│   └── 04_pure_premium_validation.ipynb
└── reports/
    ├── actuarial_study_notes.md    # this file
    ├── project_summary.md         # final findings
    └── figures/                   # selected charts
```

The existing `src/` folder can remain if useful; extracting shared code into it is optional. A short run order in README should explain which notebook generates the processed data and how to recreate the original train/test partition. Each downstream notebook may load the generated data; it need not repeat all cleaning code. Record exact data versions and the software environment. If Git ignored CSVs have ever been committed, ignoring them alone does not remove their history; verify `git status` and tracked files before the final push.

### Five figures to retain

1. Driver-age frequency with exposure or confidence intervals.
2. BonusMalus exposure and frequency.
3. Adjusted versus unadjusted driver-age relativities (already produced).
4. Lorenz curve of claim costs (already produced).
5. Final observed-versus-predicted risk calibration plot (produced).

### Review questions for MAS-I / MAS-II preparation

- Why is an exposure-weighted rate different from the probability of at least one claim?
- Derive the null and grouped Poisson maximum likelihood estimators.
- Why is log exposure an offset rather than a fitted predictor?
- How do a log-link coefficient and the exponentiated intercept differ in interpretation?
- Why did the age effects change after adding BonusMalus? Why is that not a causal finding?
- What is the difference between likelihood fit, predictive deviance, calibration, and dispersion?
- How can unobserved heterogeneity produce overdispersion?
- What assumptions justify multiplying frequency and severity, and what happens when losses are dominated by a few claims?
- Why should validation and test data be separated, and what leakage risks remain in this dataset?

### Optional extension backlog (not required for v1)

Negative Binomial or quasi-Poisson inference, influence diagnostics, alternative exposure/count cleaning sensitivity, splines, interactions, Gamma versus lognormal severity comparisons (with appropriate retransformation), separate large-loss model, machine learning benchmarks, and more detailed time/customer-level validation if suitable identifiers become available.

---
**Completion rule:** Deliver one defensible frequency-severity model, an honest comparison to simple benchmarks, held-out evaluation, and concise documentation. A more elaborate model is not necessary to complete the portfolio project.
