"""Pilot simulation: does an EHR-informed prior improve early Bayesian accrual prediction?
Model (Gajewski, Simon & Carlson 2008 constant-accrual model): accrual ~ Poisson process with rate lam,
prior lam ~ Gamma(n_prior, n_prior/rate_prior) -> prior worth n_prior patients.
All data are SYNTHETIC; the assumptions are listed in ASSUMPTIONS below."""
import numpy as np
rng=np.random.default_rng(2027)
ASSUMPTIONS=dict(n_trials=2000, planned_months=36, target=60, monitor_month=6,
  optimism_logmean=np.log(1.5), optimism_logsd=0.35,   # planned rate overstates true rate ~1.5x (assumed)
  consent_a=6, consent_b=24,                           # true share of EHR-eligible patients who enroll ~ Beta(6,24), mean 0.2
  ehr_window_months=12, prior_weight=0.5)              # prior worth 50% of target (as in the 2008 paper's P)
A=ASSUMPTIONS
N=A["n_trials"]; T=A["planned_months"]; n=A["target"]; t0=A["monitor_month"]
lam=rng.lognormal(np.log(n/T*0.8),0.5,N)                    # true monthly rates; many trials under-accrue
planned=np.full(N,n/T)*1.0                                  # investigators plan to hit target exactly
planned=lam*rng.lognormal(A["optimism_logmean"],A["optimism_logsd"],N)  # their stated rate
consent=rng.beta(A["consent_a"],A["consent_b"],N)
ehr_eligible=rng.poisson(lam/consent*A["ehr_window_months"])   # eligible patients seen in last 12 months
hist_consent=A["consent_a"]/(A["consent_a"]+A["consent_b"])     # known historical average consent share
ehr_rate=ehr_eligible*hist_consent/A["ehr_window_months"]
m_obs=rng.poisson(lam*t0)                                    # accrued by month 6
remaining=T-t0
true_total=m_obs+rng.poisson(lam*remaining)
reach=(true_total>=n)
def predict(prior_rate,label,S=4000):
    a=A["prior_weight"]*n; b=a/np.maximum(prior_rate,1e-6)
    a_post=a+m_obs; b_post=b+t0
    draws=rng.gamma(a_post[:,None],1/b_post[:,None],(N,S))
    tot=m_obs[:,None]+rng.poisson(draws*remaining)
    p=(tot>=n).mean(1); med=np.median(tot,1); lo,hi=np.percentile(tot,[5,95],1)
    brier=np.mean((p-reach)**2); mae=np.mean(np.abs(med-true_total))
    cover=np.mean((true_total>=lo)&(true_total<=hi))
    auc_flag=np.mean(p[~reach]<0.5)  # share of failing trials flagged (P<0.5) at month 6
    false_alarm=np.mean(p[reach]<0.5)
    return label,brier,mae,cover,auc_flag,false_alarm
rows=[predict(planned,"Investigator-planned prior (current practice)"),
      predict(ehr_rate,"EHR-informed prior (proposed)"),
      predict(np.sqrt(planned*ehr_rate),"Blend (geometric mean)")]
print(f"trials={N}, share truly reaching target={reach.mean():.1%}")
print(f"{'method':48s} Brier  MAE   90%PI-cover  failing-flagged  false-alarm")
for r in rows: print(f"{r[0]:48s} {r[1]:.3f} {r[2]:5.1f}  {r[3]:.1%}        {r[4]:.1%}           {r[5]:.1%}")

# Sensitivity: what if the historical consent share used to convert EHR counts is wrong?
print("\nSensitivity: EHR conversion factor misspecified by factor k (Brier / MAE)")
for k in [0.67,1.0,1.5,2.0]:
    e=ehr_rate*k
    r1=predict(e,"ehr"); r2=predict(np.sqrt(planned*e),"blend")
    print(f"k={k:<4} EHR prior {r1[1]:.3f}/{r1[2]:.1f}   blend {r2[1]:.3f}/{r2[2]:.1f}   (planned prior {rows[0][1]:.3f}/{rows[0][2]:.1f})")
