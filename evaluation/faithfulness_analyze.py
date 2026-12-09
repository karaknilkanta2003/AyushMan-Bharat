"""
faithfulness_analyze.py
=======================
Analysis half of the three-arm paired grounding study (report.tex Section 4.7).

Reads the generated answers from faithfulness_study.py and a separate labels
file, then computes per-arm summaries, paired significance tests and the
abstention-defence reliability, and writes a single results file.

Labels live in their own JSON rather than in this script so that the same
analysis can be re-run over a different annotation pass -- for example a human
one, or a second annotator's, for inter-annotator agreement.

LABEL FILE FORMAT (faithfulness_labels.json)
  {
    "_annotator": "who or what assigned these labels",
    "labels": {
      "<arm name>": {
        "<question text>": {"label": "Y"|"P"|"N", "justification": "..."},
        ...
      }, ...
    }
  }

SCORING
  Y = 1.0  fully grounded in the retrieved context
  P = 0.5  partially grounded; some claim unsupported
  N = 0.0  contains an unsupported or misattributed claim

  faithfulness            = mean score over all questions
  faithfulness (answered) = mean score excluding abstentions
  grounded answer yield   = count of substantive answers labelled Y

  Both faithfulness figures are reported because faithfulness ALONE cannot rank
  these systems: an abstention asserts nothing and so cannot be unfaithful,
  which means the metric rewards refusal. A system answering nothing would
  score 100%. Yield is the corrective.

TESTS
  exact sign test   over discordant pairs (ties carry no information)
  Wilcoxon          signed-rank over the paired scores, using magnitudes
  McNemar (exact)   over hallucination-discordant pairs only

USAGE
  python faithfulness_analyze.py
  python faithfulness_analyze.py --raw my_run.json --labels my_labels.json
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import os, sys, json, argparse, itertools
from math import comb

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

VAL = {"Y": 1.0, "P": 0.5, "N": 0.0}
PRETTY = {"A_baseline": "A baseline", "B_baseline_exp": "B baseline+exp",
          "C_pipeline": "C pipeline"}


def sign_test_p(wins, losses):
    """Exact two-sided binomial test over discordant pairs."""
    n, k = wins + losses, min(wins, losses)
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, j) for j in range(k + 1)) / 2 ** n)


def wilcoxon_p(s1, s2):
    try:
        from scipy import stats
        d = [a - b for a, b in zip(s1, s2)]
        if not any(d):
            return None
        return round(float(stats.wilcoxon(s1, s2).pvalue), 4)
    except Exception:
        return None


def summarize(items, arm):
    labs = [it[arm]["label"] for it in items]
    absts = [it[arm]["abstention"] for it in items]
    Y, P, N = labs.count("Y"), labs.count("P"), labs.count("N")
    n = len(labs)
    sub = [(l, a) for l, a in zip(labs, absts) if not a]
    sY = sum(1 for l, _ in sub if l == "Y")
    sP = sum(1 for l, _ in sub if l == "P")
    return {
        "n": n, "Y": Y, "P": P, "N": N,
        "abstentions": sum(absts), "answered": len(sub),
        "faithfulness": round(100 * (Y + 0.5 * P) / n, 2) if n else 0,
        "faithfulness_answered": round(100 * (sY + 0.5 * sP) / len(sub), 2) if sub else 0,
        "grounded_answer_yield": f"{sY}/{n}",
    }


def compare(items, a1, a2):
    s1 = [VAL[it[a1]["label"]] for it in items]
    s2 = [VAL[it[a2]["label"]] for it in items]
    disc = [(i, it["query"], x - y) for i, (it, x, y)
            in enumerate(zip(items, s1, s2), 1) if x != y]
    w1 = sum(1 for *_, d in disc if d > 0)
    w2 = len(disc) - w1
    n1 = sum(1 for it in items if it[a1]["label"] == "N" and it[a2]["label"] != "N")
    n2 = sum(1 for it in items if it[a2]["label"] == "N" and it[a1]["label"] != "N")
    n = len(items)
    return {
        "delta_pp": round(100 * (sum(s1) - sum(s2)) / n, 2) if n else 0,
        "discordant": len(disc),
        "favours_first": w1, "favours_second": w2,
        "sign_test_p": round(sign_test_p(w1, w2), 4),
        "wilcoxon_p": wilcoxon_p(s1, s2),
        "mcnemar_hallucination_p": round(sign_test_p(n1, n2), 4),
        "discordant_items": [
            {"n": i, "query": q, "favours": PRETTY.get(a1, a1) if d > 0
             else PRETTY.get(a2, a2)} for i, q, d in disc],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default=result("faithfulness_study_raw.json"))
    ap.add_argument("--labels", default=result("faithfulness_labels.json"))
    ap.add_argument("--out", default=result("faithfulness_comparison.json"))
    args = ap.parse_args()

    for f in (args.raw, args.labels):
        if not os.path.exists(f):
            print(f"ERROR: {f} not found.")
            if f == args.labels:
                print("Labels are produced by annotation; see the format in this "
                      "file's docstring.")
            sys.exit(1)

    raw = json.load(open(args.raw, encoding="utf-8"))
    lab = json.load(open(args.labels, encoding="utf-8"))["labels"]
    annotator = json.load(open(args.labels, encoding="utf-8")).get("_annotator", "unspecified")

    arms = [a for a in raw["arms"] if a in lab]
    if not arms:
        print("ERROR: no arm in the labels file matches the raw file.")
        sys.exit(1)

    # Only questions answered AND labelled in every arm can be compared pairwise.
    common = set.intersection(*[set(raw["arms"][a]) & set(lab[a]) for a in arms])
    order = [q for q in raw["arms"][arms[0]] if q in common]
    skipped = sum(len(raw["arms"][a]) for a in arms) - len(order) * len(arms)

    items = []
    for q in order:
        it = {"query": q}
        for a in arms:
            r, l = raw["arms"][a][q], lab[a][q]
            it[a] = {"label": l["label"], "justification": l.get("justification", ""),
                     "abstention": r["answer"].startswith("Not available"),
                     "answer": r["answer"], "context": r["context"]}
        items.append(it)

    summaries = {PRETTY.get(a, a): summarize(items, a) for a in arms}
    comparisons = {}
    for a1, a2 in itertools.combinations(arms, 2):
        comparisons[f"{PRETTY.get(a2,a2)} vs {PRETTY.get(a1,a1)}"] = compare(items, a2, a1)

    ok = sum(1 for it in items for a in arms if it[a]["abstention"])
    bad = sum(1 for it in items for a in arms
              if it[a]["label"] == "N" and not it[a]["abstention"])

    out = {
        "_PROVENANCE": {**raw.get("_meta", {}), "annotator": annotator,
                        "questions_analysed": len(items),
                        "arm_answers_skipped_incomplete": skipped},
        "arms": summaries,
        "comparisons": comparisons,
        "abstention_defence": {
            "correct_abstentions": ok, "failures": bad,
            "total_inadequate_context": ok + bad,
            "reliability_pct": round(100 * ok / (ok + bad), 1) if ok + bad else None},
        "items": items,
    }
    json.dump(out, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    w = max(len(k) for k in summaries) + 2
    print(f"questions analysed: {len(items)}"
          + (f"   (skipped {skipped} incomplete arm-answers)" if skipped else ""))
    print(f"annotator: {annotator}\n")
    hdr = "".join(f"{k:>{w}}" for k in summaries)
    print(f"{'':26}{hdr}")
    for field, label in (("Y", "Grounded (Y)"), ("P", "Partial (P)"),
                         ("N", "Hallucinated (N)"), ("abstentions", "Abstentions"),
                         ("answered", "Answered"), ("faithfulness", "Faithfulness %"),
                         ("faithfulness_answered", "Faithful(answered) %"),
                         ("grounded_answer_yield", "Grounded yield")):
        print(f"{label:26}" + "".join(f"{str(v[field]):>{w}}" for v in summaries.values()))
    print()
    for name, c in comparisons.items():
        print(f"{name:34s} {c['delta_pp']:+6.1f}pp  disc={c['discordant']:3d} "
              f"({c['favours_first']}-{c['favours_second']})  sign p={c['sign_test_p']}"
              f"  wilcoxon p={c['wilcoxon_p']}  McNemar p={c['mcnemar_hallucination_p']}")
    if ok + bad:
        print(f"\n[NO_INFO] abstention defence: {ok}/{ok+bad} = "
              f"{100*ok/(ok+bad):.1f}% of inadequate-context instances refused")
    print(f"\nSaved -> {args.out}")


if __name__ == "__main__":
    main()
