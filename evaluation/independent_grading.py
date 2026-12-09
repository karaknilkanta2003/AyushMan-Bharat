"""
independent_grading.py
======================
Re-scores Context Relevance and Alignment with encoders that took no part in
retrieval, to test whether the headline result is an artefact of grading the
pipeline with its own embedding model.

THE PROBLEM THIS ADDRESSES
--------------------------
Both pre-specified metrics are cosine similarities computed with
all-mpnet-base-v2 -- the same model that performs dense retrieval, and the same
model whose similarity the compression stage maximises when it selects
sentences. The pipeline is therefore partly graded on the quantity it optimises.

That alone would be a weak objection; what makes it worth testing is the
pattern. Every metric that shows a significant effect is an mpnet cosine
(Context Relevance, Alignment), and every metric that does not share the encoder
shows nothing (Context Precision, Keyword Recall, NDCG@4). Two explanations fit:
the encoder-based metrics are more sensitive, or they are partly circular. The
two are distinguished by grading with an encoder that never saw the retrieval.

METHOD
------
The assembled context of every configuration and query is saved verbatim by
eval_metrics.py. This script re-embeds those saved contexts, the queries and the
ideal answers with each independent encoder and recomputes the two metrics. No
retrieval is re-run: the contexts are held fixed and only the ruler changes.

If the effect survives under an encoder with a different architecture and
training objective, circularity does not explain it. If it collapses, the
headline result was an artefact and must be withdrawn.

    python independent_grading.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import json, os, sys

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import warnings; warnings.filterwarnings("ignore")

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from scipy import stats
except ImportError:
    print("ERROR: scipy is required. pip install scipy"); sys.exit(1)
import numpy as np

IN_FILE  = result("eval_results.json")
OUT_FILE = result("independent_grading.json")

# Chosen for independence from the retrieval encoder, not for quality.
# LaBSE is a different architecture and a different training objective
# (translation ranking); MiniLM-L6 is a much smaller distilled model. Neither
# took any part in retrieval, compression or the original grading.
GRADERS = [
    ("sentence-transformers/LaBSE", "LaBSE"),
    ("sentence-transformers/all-MiniLM-L6-v2", "MiniLM-L6"),
]
RETRIEVAL_ENCODER = "all-mpnet-base-v2"

CONTRASTS = [("Upgraded (tau=0.30)", "Full System"),
             ("Upgraded +exp (tau=0.30)", "Full System"),
             ("Upgraded (tau=0.30)", "Baseline"),
             ("w/o Reranking", "Full System")]


def cos(a, b):
    d = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / d) if d else 0.0


def main():
    data = json.load(open(IN_FILE, encoding="utf-8"))
    contexts = data.get("contexts")
    if not contexts:
        print("ERROR: eval_results.json has no saved contexts.\n"
              "       Re-run eval_metrics.py (it now persists them).")
        sys.exit(1)

    # TEST_SET carries the queries and the hand-written ideal answers.
    from eval_metrics import TEST_SET
    queries = [t["query"] for t in TEST_SET]
    ideals  = [t["ideal"] for t in TEST_SET]

    from sentence_transformers import SentenceTransformer

    out = {"_note": ("Context Relevance and Alignment recomputed over the SAME saved "
                     "contexts with encoders that took no part in retrieval. Only the "
                     "ruler changes; the retrieved evidence is held fixed."),
           "retrieval_encoder": RETRIEVAL_ENCODER, "graders": {}}

    for model_id, short in GRADERS:
        print("=" * 74)
        print(f"GRADER: {short}   ({model_id})")
        print("=" * 74)
        model = SentenceTransformer(model_id, device="cpu")
        q_emb = model.encode(queries, show_progress_bar=False, batch_size=8)
        i_emb = model.encode(ideals,  show_progress_bar=False, batch_size=8)

        per_cfg = {}
        for cfg, ctxs in contexts.items():
            # Match the original measurement exactly: first 2000 chars.
            c_emb = model.encode([c[:2000] for c in ctxs],
                                 show_progress_bar=False, batch_size=8)
            per_cfg[cfg] = {
                "ans_rel":  [max(0.0, cos(q_emb[i], c_emb[i])) for i in range(len(ctxs))],
                "faithful": [max(0.0, cos(i_emb[i], c_emb[i])) for i in range(len(ctxs))],
            }

        rows = {}
        for treat, ref in CONTRASTS:
            if treat not in per_cfg or ref not in per_cfg:
                continue
            entry = {}
            for key, name in [("ans_rel", "Context Relevance"), ("faithful", "Alignment")]:
                x, y = per_cfg[treat][key], per_cfg[ref][key]
                t, p = stats.ttest_rel(x, y)
                mx, my = float(np.mean(x)), float(np.mean(y))
                entry[name] = {"ref_mean": round(my, 4), "treat_mean": round(mx, 4),
                               "delta_pct": round((mx - my) / my * 100, 2) if my else None,
                               "t": round(float(t), 4), "p": float(p)}
                print(f"  {name:20s} {my:.4f} -> {mx:.4f} "
                      f"({entry[name]['delta_pct']:+6.1f}%)  t={t:+7.4f}  p={p:.6f}")
            rows[f"{treat} vs {ref}"] = entry
            print(f"    ^ {treat}  vs  {ref}\n")
        out["graders"][short] = {"model_id": model_id, "contrasts": rows}
        del model

    json.dump(out, open(OUT_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"Saved -> {OUT_FILE}")


if __name__ == "__main__":
    main()
