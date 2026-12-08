# Automobile Insurance Pricing | Frequency–Severity GLMs

An actuarial portfolio project estimating annual pure premiums for French motor third-party liability insurance using Python, exposure-adjusted Poisson regression and claim severity modeling.

## Results at a glance

- Reconciled 678,013 raw policy records and 26,639 raw severity records into an analytical portfolio of **678,007 policies and 26,383 claims**.
- Investigated 9,117 policy-level count discrepancies and documented reconstruction and exposure adjustments.
- Compared six Poisson frequency models and two severity models using a policy-level fitting/validation split.
- Selected a comprehensive Poisson GLM without BonusMalus (M4) and constant mean severity for the primary pricing model. Retained M5, including BonusMalus, as a retrospective comparison because its measurement timing was not verified.
- Evaluated the selected framework on **135,602 held-out policies**. M4 reduced mean Poisson deviance by **1.91%** versus the null model; M5 achieved **5.21%** retrospectively.

## Held-out evaluation

| Metric | M0: Constant benchmark | M4: Primary | M5: Retrospective |
|---|---:|---:|---:|
| Mean Poisson deviance | 0.253443 | 0.248595 | 0.240235 |
| Reduction vs. M0 | — | 1.91% | 5.21% |
| Expected claims | 5,275.29 | 5,274.59 | 5,267.46 |
| Claim actual/expected | 100.03% | 100.05% | 100.18% |
| Expected losses | €12,146,549 | €12,144,922 | €12,128,508 |
| Loss actual/expected | 92.04% | 92.06% | 92.18% |
| Expected annual pure premium | €169.51 | €169.48 | €169.25 |

Actual test experience: 5,277 claims, €11,180,276.73 losses, €156.02 annual loss per exposure-year. Models were refitted on the original 80% training partition after validation-based selection. All use training mean severity of €2,302.54. The test set was not used to tune the models.

## Risk segmentation and calibration

![Observed and predicted annual pure premium by M4 risk decile](reports/figures/pure_premium_calibration.png)

The highest predicted risk decile had observed annual losses of €319.95 versus €58.31 for the lowest. Calibration is imperfect, particularly for lower risk groups. The primary model overestimated aggregate losses by 8.63% relative to actual losses.

## Methodology

1. Acquire the public freMTPL2 frequency and severity datasets from OpenML.
2. Validate policy identifiers, reconcile claim counts, exclude unmatched claims and six anomalous high-count policies, and cap exposure at one year.
3. Explore exposure-weighted claim rates, risk relativities, loss concentration, and relationships among predictors.
4. Fit Poisson GLMs with log exposure offset and compare validation mean Poisson deviance; fit a Gamma log-link severity GLM and constant benchmark.
5. Select the constant severity benchmark (validation Gamma deviance 1.535820 versus 1.624247 for the Gamma GLM), refit selected frequency structures on full training data, and evaluate the combined predictions on held-out policies.

Annual pure premium = predicted annual claim frequency × expected cost per claim. Expected policy loss = annual pure premium × exposure. Pure premiums exclude expenses, profit, taxes, inflation and other loadings.

### Key exploratory findings

- The age 18–20 frequency relativity fell from 3.319 to 1.465 after adjusting for BonusMalus (reference: ages 31–40), illustrating the difference between marginal and conditional associations.
- The largest 1% of training claims accounted for 39.46% of training losses. One claim alone represented 8.39%.
- Sparse exposure at extreme driver ages leads to unstable observed rates; Area and Density carry overlapping geographical information.

## Reproducing the analysis

From the repository root, recreate the environment and download the data:

```bash
conda env create -f environment.yml
conda activate pnc-pricing
python scripts/download_data.py
jupyter lab
```

If the environment already exists, activate it instead. Run the notebooks in order, top to bottom:

| Notebook | Purpose |
|---|---|
| `01_data_exploration.ipynb` | Reconciliation, validation, EDA and processed CSV creation |
| `02_frequency_model.ipynb` | Six Poisson GLMs and model comparison |
| `03_severity_model.ipynb` | Constant severity and Gamma GLM comparison |
| `04_pure_premium_validation.ipynb` | Final refitting, policy predictions, test evaluation and calibration |

The notebooks use a policy-level 80/20 training/test split (seed 42) and an additional 80/20 fitting/validation split of training (seed 43). Keep input row order unchanged to reproduce the splits. Raw and processed CSV files are intended to remain local and excluded from Git.

## Reports

- [Project summary](reports/project_summary.md): detailed findings, evaluation and limitations.
- [Actuarial study notes](reports/actuarial_study_notes.md): mathematical derivations, interpretation and optional extensions.

## Limitations

This is an educational retrospective pricing exercise, not a commercial rate indication. Reconstructed claim counts and capped exposures rely on assumptions; the data do not independently establish correctness of every observation. BonusMalus timing is unverified, and models including it may suffer target leakage. Poisson dispersion remains above one (M4 1.677 and M5 1.709 on the fitting partition); nonrobust inference is provisional. Constant severity ignores risk-specific cost differences and is sensitive to large losses. Random policy splits do not establish future-period performance or independence of unidentified repeat customers. No test-set recalibration was performed.

## Data and methodological reference

- OpenML: [freMTPL2freq, ID 41214](https://www.openml.org/d/41214), [freMTPL2sev, ID 41215](https://www.openml.org/d/41215).
- Wüthrich, M. V., & Merz, M. (2023). *Statistical Foundations of Actuarial Learning and its Applications*, Appendix B. Springer. [DOI](https://doi.org/10.1007/978-3-031-12409-9_13).
