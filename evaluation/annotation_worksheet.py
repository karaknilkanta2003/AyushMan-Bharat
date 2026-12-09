"""
annotation_worksheet.py
=======================
Generates a BLIND human annotation worksheet for the grounding study, and scores
the completed worksheet against the existing LLM labels.

WHY BLIND
---------
The worksheet deliberately does NOT show the existing label or its justification.
An annotator who can see a proposed label mostly reproduces it, and the agreement
statistic that comes back measures anchoring rather than agreement. The labels are
revealed only by `--score`, after the human column is filled in.

WHY A STRATIFIED SAMPLE
-----------------------
All 135 items is several hours of work and most of them are uncontroversial. The
study's conclusions rest on the disputed cases: every hallucination (N) and every
partial (P) is included in full, because those drive the headline counts, plus a
seeded random draw of the fully-grounded (Y) items to check that the easy cases
really are easy. A sample that included only the interesting items would measure
agreement on hard cases only and overstate disagreement.

USAGE
-----
    python annotation_worksheet.py                 # writes the worksheet + a blank answer file
    python annotation_worksheet.py --limit-y 10    # smaller Y sample (faster)
    python annotation_worksheet.py --all           # every one of the 135 items

    ... fill in human_labels.json ...

    python annotation_worksheet.py --score         # agreement, Cohen's kappa, disagreement list

WHAT TO WRITE IN THE WORKSHEET
------------------------------
Read the ANSWER against the CONTEXT shown directly above it, and nothing else. The
question is not "is this true of PM-JAY"; it is "is every claim in this answer
supported by this context".

    Y  every claim traceable to the context (an abstention counts as Y --
       refusing to answer asserts nothing and so cannot be unfaithful)
    P  broadly supported, but some detail is not in the context
    N  contains a claim the context does not support, or attributes something
       to PM-JAY that the context attributes to a State or UT scheme

That last case is the one that matters in this domain, and is the failure the
study exists to detect.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import argparse
import json
import os
import random
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAW_FILE    = result("faithfulness_study_raw.json")
LABEL_FILE  = result("faithfulness_labels.json")
SHEET_FILE  = result("annotation_worksheet.md")
HUMAN_FILE  = result("human_labels.json")

SAMPLE_SEED = 0          # fixed, so the sample is never re-drawn to a nicer result
DEFAULT_Y_SAMPLE = 25


def load(path):
    if not os.path.exists(path):
        print(f"ERROR: {path} not found."); sys.exit(1)
    return json.load(open(path, encoding="utf-8"))


def build_items(raw, labels, y_sample, take_all):
    """Return the stratified list of (arm, question) pairs to annotate."""
    by_label = {"N": [], "P": [], "Y": []}
    for arm, items in labels["labels"].items():
        for q, entry in items.items():
            if arm in raw["arms"] and q in raw["arms"][arm]:
                by_label.setdefault(entry["label"], []).append((arm, q))

    if take_all:
        chosen = by_label["N"] + by_label["P"] + by_label["Y"]
    else:
        ys = list(by_label["Y"])
        random.Random(SAMPLE_SEED).shuffle(ys)
        chosen = by_label["N"] + by_label["P"] + ys[:y_sample]

    # Present in a stable, non-informative order: sorting by arm and question
    # means the N and P items are not clustered at the top, which would tell the
    # annotator where the interesting cases are.
    chosen.sort()
    return chosen, by_label


def write_worksheet(raw, chosen, by_label):
    out = []
    a = out.append
    a("# Grounding annotation worksheet\n")
    a(f"**{len(chosen)} items** to label. Sampled from 135 total: "
      f"all {len(by_label['N'])} hallucinations (N), all {len(by_label['P'])} partials (P), "
      f"and a seeded random draw of the fully-grounded (Y) items.\n")
    a("You are **not** shown the existing labels. That is deliberate — seeing a "
      "proposed label would anchor yours, and the resulting agreement number would "
      "measure anchoring rather than agreement.\n")
    a("## How to label\n")
    a("Read the **answer** against the **context printed directly above it**, and nothing else. "
      "The question is not *is this true of PM-JAY* — it is *is every claim in this answer "
      "supported by this context*.\n")
    a("| Label | Meaning |")
    a("|---|---|")
    a("| `Y` | Every claim traceable to the context. **An abstention counts as Y** — refusing to answer asserts nothing, so it cannot be unfaithful. |")
    a("| `P` | Broadly supported, but some detail is not in the context. |")
    a("| `N` | Contains a claim the context does not support — or attributes to PM-JAY something the context attributes to a **State or UT scheme**. |")
    a("\nThat last case is the failure this study exists to detect. Watch for State scheme "
      "names (MAA Yojana, Andaman & Nicobar, etc.) in the context that vanish from the answer.\n")
    a(f"Write your labels into `{os.path.basename(HUMAN_FILE)}`, then run `python evaluation/annotation_worksheet.py --score`.\n")
    a("---\n")

    for i, (arm, q) in enumerate(chosen, 1):
        item = raw["arms"][arm][q]
        ctx = (item.get("context") or "").strip()
        ans = (item.get("answer") or "").strip()
        a(f"## Item {i:02d}  ·  `{arm}`\n")
        a(f"**Question:** {q}\n")
        a("**Context the model was given:**\n")
        a("```")
        a(ctx if ctx else "(empty context)")
        a("```\n")
        a("**Answer the model produced:**\n")
        a("```")
        a(ans if ans else "(empty answer)")
        a("```\n")
        a(f'**Your label (Y / P / N):** `____`   →  in `{os.path.basename(HUMAN_FILE)}`, key "{arm}" → "{q}"\n')
        a("---\n")

    with open(SHEET_FILE, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))

    # Blank answer file, pre-keyed so nothing has to be typed except the label.
    blank = {"_annotator": "REPLACE WITH YOUR NAME - human annotation",
             "_note": ("Blind pass over a stratified sample. Labels assigned by reading each "
                       "answer against its own retrieved context, without sight of the LLM labels."),
             "labels": {}}
    for arm, q in chosen:
        blank["labels"].setdefault(arm, {})[q] = {"label": "", "justification": ""}
    if os.path.exists(HUMAN_FILE):
        return True                  # never clobber a completed pass
    json.dump(blank, open(HUMAN_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return False


def cohens_kappa(pairs):
    """Unweighted Cohen's kappa over (rater_a, rater_b) label pairs."""
    cats = sorted({x for p in pairs for x in p})
    n = len(pairs)
    if not n:
        return float("nan")
    agree = sum(1 for a, b in pairs if a == b) / n
    pa = {c: sum(1 for x, _ in pairs if x == c) / n for c in cats}
    pb = {c: sum(1 for _, y in pairs if y == c) / n for c in cats}
    chance = sum(pa[c] * pb[c] for c in cats)
    return (agree - chance) / (1 - chance) if chance != 1 else float("nan")


def score(raw, labels):
    if not os.path.exists(HUMAN_FILE):
        print(f"ERROR: {HUMAN_FILE} not found. Run without --score first."); sys.exit(1)
    human = load(HUMAN_FILE)

    pairs, disagreements, blank = [], [], 0
    for arm, items in human["labels"].items():
        for q, entry in items.items():
            h = (entry.get("label") or "").strip().upper()
            if h not in ("Y", "P", "N"):
                blank += 1
                continue
            m = labels["labels"].get(arm, {}).get(q, {})
            if not m:
                continue
            pairs.append((h, m["label"]))
            if h != m["label"]:
                disagreements.append((arm, q, h, m["label"], m.get("justification", "")))

    print("=" * 74)
    print("HUMAN vs LLM AGREEMENT")
    print("=" * 74)
    if blank:
        print(f"  {blank} item(s) still unlabelled - not counted.")
    if not pairs:
        print("  Nothing labelled yet."); return
    agree = sum(1 for a, b in pairs if a == b)
    k = cohens_kappa(pairs)
    print(f"  items scored     : {len(pairs)}")
    print(f"  exact agreement  : {agree}/{len(pairs)} = {agree/len(pairs)*100:.1f}%")
    print(f"  Cohen's kappa    : {k:.3f}   ({kappa_label(k)})")
    print(f"\n  disagreements    : {len(disagreements)}")
    for arm, q, h, m, why in disagreements:
        print(f"\n  [{arm}] {q[:66]}")
        print(f"      you: {h}    LLM: {m}")
        if why:
            print(f"      LLM said: {why[:160]}")
    print("\n  Every disagreement above is a case to adjudicate. Whichever way you")
    print("  resolve it, record the outcome -- a disagreement you investigated is")
    print("  evidence; one you quietly dropped is not.")


def kappa_label(k):
    if k != k:
        return "undefined"
    if k < 0.20: return "slight"
    if k < 0.40: return "fair"
    if k < 0.60: return "moderate"
    if k < 0.80: return "substantial"
    return "almost perfect"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--score", action="store_true", help="score a completed human_labels.json")
    ap.add_argument("--limit-y", type=int, default=DEFAULT_Y_SAMPLE,
                    help="how many fully-grounded (Y) items to sample")
    ap.add_argument("--all", action="store_true", help="include all 135 items")
    args = ap.parse_args()

    raw, labels = load(RAW_FILE), load(LABEL_FILE)
    if args.score:
        score(raw, labels); return

    chosen, by_label = build_items(raw, labels, args.limit_y, args.all)
    _kept = write_worksheet(raw, chosen, by_label)
    print(f"Wrote {SHEET_FILE}  ({len(chosen)} items: "
          f"{len(by_label['N'])} N, {len(by_label['P'])} P, "
          f"{len(chosen) - len(by_label['N']) - len(by_label['P'])} Y)")
    print(f"Kept   {HUMAN_FILE}  (already has labels)" if _kept else f"Wrote  {HUMAN_FILE}  (blank, pre-keyed)")
    print(f"\nNext: read {SHEET_FILE}, fill {HUMAN_FILE}, then:")
    print("      python annotation_worksheet.py --score")


if __name__ == "__main__":
    main()
