"""
significance_tests.py
=====================
Paired significance tests over every metric and every contrast of interest,
computed from the per-query arrays that eval_metrics.py already saves.

eval_metrics.py itself tests only the two PRE-SPECIFIED metrics (Context
Relevance and Alignment) against Full System, and applies a Bonferroni
correction for those two. That is the confirmatory analysis. This script adds
the remaining three metrics and three further contrasts as an EXPLORATORY
analysis, so that claims like "Context Precision did not improve" are backed by
a number rather than an impression.

The distinction matters and is preserved in the output:

  PRIMARY (confirmatory)   Context Relevance, Alignment  vs Full System
                           Bonferroni alpha = 0.05 / 2 = 0.025
  SECONDARY (exploratory)  everything else
                           uncorrected p-values, reported descriptively;
                           a "significant" secondary result is a hypothesis,
                           not a finding

Reads  : eval_results.json   (written by eval_metrics.py)
Writes : significance_tests.json
Cost   : no API calls, no model loading, runs in under a second.

    python significance_tests.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import json, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from scipy import stats
except ImportError:
    print("ERROR: scipy is required. pip install scipy")
    sys.exit(1)

import random


# ---------------------------------------------------------------------------
# Effect size and interval estimation
# ---------------------------------------------------------------------------
def cohens_dz(x, y):
    """Paired (within-subject) Cohen's d: mean difference over its own SD.

    A p-value answers "is this distinguishable from zero"; it says nothing about
    magnitude, and with n=50 a trivial effect can clear alpha. d_z answers "how
    large", in units of the per-query difference's own spread, so it is
    comparable across metrics measured on different scales. Conventional
    landmarks are 0.2 small, 0.5 medium, 0.8 large.
    """
    d = [a - b for a, b in zip(x, y)]
    n = len(d)
    m = sum(d) / n
    var = sum((v - m) ** 2 for v in d) / (n - 1)
    sd = var ** 0.5
    return m / sd if sd else float("nan")


def bootstrap_ci(x, y, iters=10000, alpha=0.05, seed=0):
    """Percentile bootstrap CI for the mean paired difference and the % delta.

    Resamples QUERIES, not observations: the pairing is the unit of analysis, so
    a query is drawn with both its treatment and reference score attached. This
    is reported alongside the t-test because the interval carries information the
    p-value discards -- in particular whether a "not significant" result is a
    tight interval around zero (evidence of no effect) or a wide one (no
    evidence either way). Those two are routinely conflated and mean opposite
    things for what to do next.
    """
    rng = random.Random(seed)
    n = len(x)
    idx = range(n)
    diffs, pcts = [], []
    for _ in range(iters):
        sample = [rng.choice(idx) for _ in idx]
        mx = sum(x[i] for i in sample) / n
        my = sum(y[i] for i in sample) / n
        diffs.append(mx - my)
        pcts.append((mx - my) / my * 100 if my else float("nan"))
    diffs.sort(); pcts.sort()
    lo_i = int(alpha / 2 * iters)
    hi_i = int((1 - alpha / 2) * iters) - 1
    return (diffs[lo_i], diffs[hi_i]), (pcts[lo_i], pcts[hi_i])

IN_FILE = result("eval_results.json")
OUT_FILE = result("significance_tests.json")

METRICS = [("ctx_prec", "Context Precision"),
           ("kw_recall", "Keyword Recall"),
           ("ndcg", "NDCG@4"),
           ("ans_rel", "Context Relevance"),
           ("faithful", "Alignment")]

PRIMARY_METRICS = {"ans_rel", "faithful"}
BONFERRONI = 0.05 / 2

# (treatment, reference, why this contrast exists)
CONTRASTS = [
    ("Upgraded (tau=0.30)", "Full System",
     "Adopted configuration vs the strongest legacy configuration. PRIMARY."),
    ("Upgraded +exp (tau=0.30)", "Full System",
     "Same contrast with query expansion supplied to both sides, so the "
     "retrieval architecture is isolated from expansion. PRIMARY."),
    ("Upgraded (tau=0.30)", "Baseline",
     "Adopted configuration vs the semantic-only baseline. Exploratory: this "
     "contrast is not part of the pre-specified analysis."),
    ("w/o Reranking", "Full System",
     "Isolates the cross-encoder. A negative delta means removing the "
     "re-ranker hurt. Exploratory."),
]


def effect_label(dz):
    """Conventional Cohen landmarks, reported so a reader need not recall them."""
    a = abs(dz)
    if a < 0.2:
        return "negligible"
    if a < 0.5:
        return "small"
    if a < 0.8:
        return "medium"
    return "large"


def verdict(metric_key, p):
    if metric_key in PRIMARY_METRICS:
        if p < BONFERRONI:
            return "SIGNIFICANT (survives Bonferroni)"
        if p < 0.05:
            return "nominally significant only"
        return "not significant"
    return "exploratory" + (" (p<0.05, uncorrected)" if p < 0.05 else "")


def main():
    if not os.path.exists(IN_FILE):
        print(f"ERROR: {IN_FILE} not found. Run eval_metrics.py first.")
        sys.exit(1)

    data = json.load(open(IN_FILE, encoding="utf-8"))
    pq = data.get("per_query_raw")
    if not pq:
        print(f"ERROR: {IN_FILE} has no per_query_raw arrays.")
        sys.exit(1)

    out = {"_note": ("Primary contrasts test the two pre-specified metrics under a "
                     "Bonferroni-corrected alpha of 0.025. All other rows are "
                     "exploratory and reported with uncorrected p-values."),
           "bonferroni_alpha": BONFERRONI,
           "n_queries": len(pq[CONTRASTS[0][1]]["ans_rel"]),
           "contrasts": {}}

    for treat, ref, why in CONTRASTS:
        if treat not in pq or ref not in pq:
            print(f"  (skipping {treat} vs {ref}: not in results)")
            continue
        print(f"\n=== {treat}  vs  {ref} ===")
        print(f"    {why}")
        rows = {}
        for key, name in METRICS:
            x, y = pq[treat][key], pq[ref][key]
            t, p = stats.ttest_rel(x, y)
            mx, my = sum(x) / len(x), sum(y) / len(y)
            delta = (mx - my) / my * 100 if my else float("nan")
            dz = cohens_dz(x, y)
            (d_lo, d_hi), (p_lo, p_hi) = bootstrap_ci(x, y)
            v = verdict(key, p)
            rows[name] = {"ref_mean": round(my, 4), "treat_mean": round(mx, 4),
                          "delta_pct": round(delta, 2), "t": round(float(t), 4),
                          "p": float(p), "verdict": v,
                          "cohens_dz": round(float(dz), 4),
                          "effect_size_label": effect_label(dz),
                          "ci95_abs": [round(d_lo, 4), round(d_hi, 4)],
                          "ci95_pct": [round(p_lo, 2), round(p_hi, 2)],
                          "ci95_excludes_zero": bool(d_lo > 0 or d_hi < 0),
                          "tier": "primary" if key in PRIMARY_METRICS else "secondary"}
            star = "*" if key in PRIMARY_METRICS else " "
            print(f"  {star}{name:20s} {my:.4f} -> {mx:.4f} ({delta:+6.1f}%)  "
                  f"t={t:+7.4f}  p={p:.6f}  d={dz:+.2f} [{effect_label(dz)}]  "
                  f"95% CI [{p_lo:+6.1f}%, {p_hi:+6.1f}%]  [{v}]")
        out["contrasts"][f"{treat} vs {ref}"] = {"rationale": why, "metrics": rows}

    json.dump(out, open(OUT_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\n(*) = pre-specified primary metric, Bonferroni alpha = {BONFERRONI}")
    print(f"Saved -> {OUT_FILE}")


if __name__ == "__main__":
    main()
