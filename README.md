# Clinical-Trial Accrual Prediction: Do EHR-Informed Priors Help?

Many clinical trials fail because they cannot enroll enough patients. This project:
1. measures how common accrual failure is in **real ClinicalTrials.gov data**, and
2. tests whether a prior built from **EHR counts of eligible patients** improves the Bayesian constant-accrual model of Gajewski, Simon & Carlson (*Statistics in Medicine*, 2008), compared with the usual investigator-planned prior.

## Key results

**Real data (ClinicalTrials.gov API v2, pulled Dec 17, 2026).** There are 13,708 US interventional cancer trials that started in 2010–2019 and are now Completed or Terminated.
- 3,529 were terminated, and **37.8% of those (1,334) gave low or slow accrual as a reason**. That is 9.7% of all ended trials.
- Trials stopped for accrual enrolled a **median of 8** participants, against **44** in completed trials.
- Accrual failure was concentrated in academic, investigator-initiated trials (49% of their terminations) and Phase 2 trials (45%), against 19% for industry trials.

![terminations](figures/accrual_terminations_by_sponsor.png)

**Simulation (2,000 synthetic trials, prediction made at month 6):**

| Prior | Brier (reach target) | MAE final accrual | 90% PI coverage | Failing trials flagged | False alarms |
|---|---|---|---|---|---|
| Investigator-planned | 0.163 | 17.9 | 61% | 69% | 4% |
| EHR-informed | 0.114 | 12.6 | 72% | 86% | 17% |
| Blend (geometric mean) | 0.106 | 11.9 | 79% | 81% | 7% |

**Sensitivity analysis:** if the factor that converts EHR counts into enrolled patients is overstated by **1.5 times or more**, the EHR prior does *worse* than current practice. So the conversion has to be learned from data, for example with a hierarchical model across past trials, not assumed. Coverage below 90% in every version also suggests relaxing the constant-rate assumption.

**Worked example:** a trial targets 60 patients in 36 months and has 7 enrolled at month 6.
- With the investigator-planned prior (1.67 patients/month), the model gives P(reach target) = 0.26.
- With an EHR-informed prior (50 eligible patients in 12 months × 20% enrollment = 0.83 patients/month), it gives P(reach target) ≈ 0.00 and a predicted median completion at month 66.

![example](figures/example_predictive.png)

## Repository layout
```
src/accrual.py                        Bayesian constant-accrual model: posterior, predictive accrual, P(reach target), completion time
scripts/01_fetch_ctgov.py             Download trials from the ClinicalTrials.gov API v2 into data/
scripts/02_accrual_terminations.py    Classify "why stopped" text; summarize by phase and sponsor
scripts/03_prior_simulation.py        Simulation: planned vs EHR-informed vs blended priors, plus sensitivity analysis
scripts/04_example_and_figures.py     Worked example and figures
results/                              Text outputs of each script
```

## Reproduce
```bash
pip install numpy matplotlib
python scripts/01_fetch_ctgov.py      # about 1 minute; writes data/*.json (not committed)
python scripts/02_accrual_terminations.py
python scripts/03_prior_simulation.py
python scripts/04_example_and_figures.py
```

## Limitations (read these)
- **Keyword classification:** the accrual flag comes from keyword matching on free-text "why stopped" fields. In a hand-check of 25 flagged trials, about 22 were clearly accrual-related, so 37.8% is approximate and probably a little high.
- **Synthetic data:** the simulation uses my assumptions (an optimism factor with median 1.5, enrollment fraction ~ Beta(6, 24), an unbiased EHR count). It shows *when* EHR priors would help, not that they do on real trials.
- **Model gaps:** real EHR eligibility counts are noisy, because criteria are only partly computable and patients are counted more than once.

## Next steps
- A hierarchical model of the EHR-to-enrollment conversion across trials, extending Shi et al. (2024, *Contemporary Clinical Trials Communications*).
- Startup-delay covariates (Ratnayake et al., 2025).
- Time-varying rates with a dynamic linear model (Beall et al., *Trials*, 2025).
- Subgroup-level accrual monitoring for underrepresented populations.

## References
- Gajewski BJ, Simon SD, Carlson SE (2008). Predicting accrual in clinical trials with Bayesian posterior predictive distributions. *Statistics in Medicine*.
- Jiang Y, Simon S, Mayo MS, Gajewski BJ (2015). Modeling and validating Bayesian accrual models on clinical data and simulations using adaptive priors. *Statistics in Medicine* 34(4):613–629.
- Shi X, Mudaranthakam DP, Wick JA, et al. (2024). Using Bayesian hierarchical modeling for performance evaluation of clinical trial accrual for a cancer center. *Contemporary Clinical Trials Communications* 38:101281.

Author: Rahul Reddy Putta. MIT License.
