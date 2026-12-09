"""
heldout_validation.py
=====================
Selects the compression threshold tau and the retrieval depth K on a DEVELOPMENT
half of the benchmark, then reports the adopted configuration's advantage on the
held-out TEST half only.

WHY THIS EXISTS
---------------
The tau sweep (report.tex Section 5.4), the K sweep (Section 5.5) and the
headline contrast were all computed over the same 50 queries. Choosing a
hyperparameter on a set and then reporting a result on that same set is
selection on the test set: the reported effect absorbs however much of the
sweep's best value was noise fitted to those particular queries. The grounding
study already holds out 28 of its 45 questions; the retrieval benchmark did not
hold out anything, which was an inconsistency in this project's own standards.

This script does not re-run retrieval. It reads the per-query arrays that
eval_metrics.py already saves and partitions them, so the whole protocol costs
under a second and can be re-run by anyone.

WHAT IT CANNOT FIX
------------------
The split is applied after the fact. It cannot undo the fact that the adopted
configuration was originally chosen while looking at all 50 queries, and it is
not a substitute for having split before the first sweep. What it does establish
is narrower and still worth having: that a selection rule applied to one half
picks the same configuration, and that the configuration's advantage survives on
queries that played no part in choosing it. A large gap between the development
and test estimates would indicate the sweep had been fitting noise.

    python heldout_validation.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import json, os, sys, random

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from scipy import stats
except ImportError:
    print("ERROR: scipy is required. pip install scipy")
    sys.exit(1)

IN_FILE  = result("eval_results.json")
OUT_FILE = result("heldout_validation.json")

SPLIT_SEED = 0          # fixed so the split is reproducible, never re-drawn
REFERENCE  = "Full System"
TAU_CONFIGS = [("Upgraded (tau=0.20)", 0.20), ("Upgraded (tau=0.25)", 0.25),
               ("Upgraded (tau=0.30)", 0.30), ("Upgraded (tau=0.35)", 0.35),
               ("Upgraded (tau=0.40)", 0.40)]
K_CONFIGS   = [("Upgraded (topK=2)", 2), ("Upgraded (topK=4)", 4),
               ("Upgraded (topK=6)", 6), ("Upgraded (topK=8)", 8)]


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def sub(arr, idx):
    return [arr[i] for i in idx]


def split_indices(n, seed=SPLIT_SEED):
    """Deterministic half/half split of the query indices."""
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    half = n // 2
    return sorted(idx[:half]), sorted(idx[half:])


def contrast(pq, cfg, ref, key, idx):
    """Paired t-test of cfg vs ref on the given metric, restricted to idx."""
    x, y = sub(pq[cfg][key], idx), sub(pq[ref][key], idx)
    t, p = stats.ttest_rel(x, y)
    mx, my = mean(x), mean(y)
    return {"treat_mean": round(mx, 4), "ref_mean": round(my, 4),
            "delta_pct": round((mx - my) / my * 100, 2) if my else float("nan"),
            "t": round(float(t), 4), "p": float(p), "n": len(idx)}


def select_on_dev(pq, candidates, dev, rule):
    """Apply a stated selection rule to the development half only."""
    scored = []
    for name, val in candidates:
        if name not in pq:
            continue
        rel = mean(sub(pq[name]["ans_rel"], dev))
        kw  = mean(sub(pq[name]["kw_recall"], dev))
        # Rule A: maximise Context Relevance.
        # Rule B: the report's stated trade-off -- the crossover of Context
        #         Relevance against Keyword Recall, i.e. the setting whose two
        #         curves are closest, which is where extra focus starts costing
        #         more lexical coverage than it buys.
        score = rel if rule == "max_relevance" else -abs(rel - kw)
        scored.append((score, name, val, rel, kw))
    scored.sort(reverse=True)
    return scored


def main():
    if not os.path.exists(IN_FILE):
        print(f"ERROR: {IN_FILE} not found. Run eval_metrics.py first.")
        sys.exit(1)
    pq = json.load(open(IN_FILE, encoding="utf-8")).get("per_query_raw")
    if not pq:
        print(f"ERROR: {IN_FILE} has no per_query_raw arrays.")
        sys.exit(1)

    n = len(pq[REFERENCE]["ans_rel"])
    dev, test = split_indices(n)
    out = {"_note": ("Hyperparameters are selected on the development half and the "
                     "contrast is reported on the held-out test half. The split is "
                     "seeded and fixed; it is never re-drawn to obtain a better result."),
           "seed": SPLIT_SEED, "n_total": n, "n_dev": len(dev), "n_test": len(test),
           "dev_indices": dev, "test_indices": test, "selection": {}, "heldout": {}}

    print("=" * 74)
    print(f"HELD-OUT VALIDATION   n={n}  ->  dev={len(dev)}  test={len(test)}  (seed {SPLIT_SEED})")
    print("=" * 74)

    for label, cands, rule in [("tau", TAU_CONFIGS, "crossover"),
                               ("tau", TAU_CONFIGS, "max_relevance"),
                               ("topK", K_CONFIGS, "max_relevance")]:
        scored = select_on_dev(pq, cands, dev, rule)
        if not scored:
            continue
        _, best_name, best_val, rel, kw = scored[0]
        print(f"\n--- selecting {label} on DEV by rule '{rule}' ---")
        for sc, nm, val, r, k in scored:
            mark = "  <-- selected" if nm == best_name else ""
            print(f"    {label}={val:<5} CtxRelev={r:.4f}  KwRecall={k:.4f}{mark}")
        held = contrast(pq, best_name, REFERENCE, "ans_rel", test)
        devc = contrast(pq, best_name, REFERENCE, "ans_rel", dev)
        print(f"  selected: {best_name}")
        print(f"    DEV  Context Relevance vs {REFERENCE}: "
              f"{devc['delta_pct']:+.1f}%  p={devc['p']:.6f}")
        print(f"    TEST Context Relevance vs {REFERENCE}: "
              f"{held['delta_pct']:+.1f}%  p={held['p']:.6f}   <-- held out")
        out["selection"][f"{label}_{rule}"] = {
            "selected": best_name, "value": best_val,
            "dev_contrast": devc, "test_contrast": held}

    # Adopted configuration, every metric, on the held-out half only.
    adopted = "Upgraded (tau=0.30)"
    print(f"\n--- adopted configuration '{adopted}' on the HELD-OUT half ---")
    for key, nm in [("ctx_prec", "Context Precision"), ("kw_recall", "Keyword Recall"),
                    ("ndcg", "NDCG@4"), ("ans_rel", "Context Relevance"),
                    ("faithful", "Alignment")]:
        c = contrast(pq, adopted, REFERENCE, key, test)
        out["heldout"][nm] = c
        print(f"    {nm:20s} {c['delta_pct']:+6.1f}%  t={c['t']:+7.4f}  p={c['p']:.6f}")

    json.dump(out, open(OUT_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\nSaved -> {OUT_FILE}")


if __name__ == "__main__":
    main()
