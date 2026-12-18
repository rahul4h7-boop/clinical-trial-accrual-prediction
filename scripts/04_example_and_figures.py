"""Worked example for one trial and figures for the README."""
import sys, json, re, collections
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from accrual import predict_final_accrual, prob_reach_target, ehr_informed_prior_rate, predicted_completion_months
root = Path(__file__).resolve().parents[1]; rng = np.random.default_rng(7)

# Worked example: target 60 patients in 36 months; 7 enrolled after 6 months.
n, T, m, t = 60, 36, 7, 6
planned = n / T                                            # investigator plan: 1.67/month
ehr = ehr_informed_prior_rate(eligible_count=50, window_months=12, enroll_fraction=0.20)  # 0.83/month
out = []
for label, rate in [("Investigator-planned prior", planned), ("EHR-informed prior", ehr)]:
    tot = predict_final_accrual(rate, n, 0.5, m, t, T, rng=rng)
    p = prob_reach_target(rate, n, 0.5, m, t, T, rng=rng)
    comp = predicted_completion_months(rate, n, 0.5, m, t, rng=rng)
    out.append(f"{label}: prior rate {rate:.2f}/mo | P(reach 60 by month 36) = {p:.2f} | "
               f"predicted total median {np.median(tot):.0f} (90% PI {np.percentile(tot,5):.0f}-{np.percentile(tot,95):.0f}) | "
               f"median completion month {np.median(comp):.0f}")
    plt.hist(tot, bins=40, alpha=0.55, label=f"{label} (P reach = {p:.2f})")
plt.axvline(n, color="k", ls="--", lw=1); plt.xlabel("Predicted total accrual at month 36"); plt.ylabel("Posterior draws")
plt.title("Example trial: 7 of 60 enrolled after 6 months"); plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(root / "figures/example_predictive.png", dpi=150); plt.close()
(root / "results/worked_example.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))

# Figure: share of terminated trials stopped for accrual, by sponsor class and phase
T_ = json.load(open(root / "data/terminated.json"))
pat = re.compile(r"accru|enrol|recruit|slow|insufficient (patient|subject|participant)|low (patient|subject|participant)|lack of (patient|subject|participant)", re.I)
def g(s, *p, d=None):
    c = s.get("protocolSection", {})
    for k in p:
        c = c.get(k, d) if isinstance(c, dict) else d
    return c
tot = collections.Counter(); acc = collections.Counter()
for s in T_:
    k = g(s, "sponsorCollaboratorsModule", "leadSponsor", "class", d="NA")
    k = {"OTHER": "Academic/other", "INDUSTRY": "Industry", "NIH": "NIH"}.get(k)
    if not k: continue
    tot[k] += 1; acc[k] += bool(pat.search(g(s, "statusModule", "whyStopped", d="") or ""))
ks = ["Academic/other", "NIH", "Industry"]
plt.bar(ks, [acc[k] / tot[k] * 100 for k in ks], color=["#3b6ea5", "#7aa6d6", "#b9cde6"])
for i, k in enumerate(ks): plt.text(i, acc[k] / tot[k] * 100 + 1, f"{acc[k]/tot[k]:.0%}\n(n={tot[k]})", ha="center", fontsize=9)
plt.ylabel("% of terminations citing low/slow accrual"); plt.ylim(0, 65)
plt.title("US interventional cancer trials started 2010-2019 (ClinicalTrials.gov)"); plt.tight_layout()
plt.savefig(root / "figures/accrual_terminations_by_sponsor.png", dpi=150); plt.close()
