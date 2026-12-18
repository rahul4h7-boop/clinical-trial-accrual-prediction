"""Bayesian constant-accrual model (Gajewski, Simon & Carlson, Statistics in Medicine, 2008).

Accrual is a Poisson process with monthly rate lam.
Prior: lam ~ Gamma(shape = P * n, rate = P * n / prior_rate), i.e. the prior is "worth" P * n patients
and centred on prior_rate (patients per month).
After m patients in t months: lam | data ~ Gamma(shape + m, rate + t).
Posterior predictive accrual over the remaining time is a gamma-Poisson (negative binomial) mixture.
"""
from __future__ import annotations
import numpy as np

def posterior(prior_rate: float, n_target: int, prior_weight: float, m: int, t: float):
    a = prior_weight * n_target
    b = a / prior_rate
    return a + m, b + t

def predict_final_accrual(prior_rate, n_target, prior_weight, m, t, total_months, draws=10000, rng=None):
    """Posterior predictive draws of total accrual by total_months."""
    rng = rng or np.random.default_rng()
    a, b = posterior(prior_rate, n_target, prior_weight, m, t)
    lam = rng.gamma(a, 1 / b, draws)
    return m + rng.poisson(lam * (total_months - t))

def prob_reach_target(prior_rate, n_target, prior_weight, m, t, total_months, draws=10000, rng=None):
    tot = predict_final_accrual(prior_rate, n_target, prior_weight, m, t, total_months, draws, rng)
    return float((tot >= n_target).mean())

def predicted_completion_months(prior_rate, n_target, prior_weight, m, t, draws=10000, rng=None):
    """Posterior predictive draws of the month at which the target is reached (gamma waiting time)."""
    rng = rng or np.random.default_rng()
    a, b = posterior(prior_rate, n_target, prior_weight, m, t)
    lam = rng.gamma(a, 1 / b, draws)
    remaining = max(n_target - m, 0)
    return t + rng.gamma(remaining, 1 / lam) if remaining else np.full(draws, t)

def ehr_informed_prior_rate(eligible_count: int, window_months: float, enroll_fraction: float) -> float:
    """Prior accrual rate from an EHR count of eligible patients seen in the last window_months."""
    return eligible_count * enroll_fraction / window_months
