"""
faithfulness_baseline.py
========================
Baseline arm of the comparative grounding study (report Section 4.7).

Runs the SAME 20 queries as faithfulness_check.py through the semantic-only
Baseline retrieval configuration -- top-4 by L2 distance, no query expansion,
no reranking, no compression -- while holding the generator, the prompt
template and the query sample constant. Retrieval is the only factor that
varies, so the two arms are directly comparable item by item.

Annotate exactly as in faithfulness_check.py:
  Y = fully grounded in the retrieved context
  P = partially grounded
  N = contains unsupported or hallucinated claims

Saves to faithfulness_baseline_results.json. Pair it against
faithfulness_results.json to recover the comparison in
faithfulness_comparison.json.

NOTE ON SCORING: an abstention ("Not available in documents.") asserts nothing
and so cannot be unfaithful, which means faithfulness rewards refusal. The
baseline abstains far more often than the pipeline, so the headline score is
not a fair ranking between arms. This script therefore reports the score both
with and without abstentions, and prints the answer rate alongside.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import os, sys, json, random
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

print("[1/2] Loading pipeline and vector store...")
from rag_pipeline import create_vector_store, generate_answer, PROVIDERS
from eval_metrics import TEST_SET, retrieve, TOP_K_SEARCH, TOP_K_CONTEXT

# Search-string prefix used by both the eval Baseline config and retrieve_context().
PREFIX = "Ayushman Bharat PM-JAY "
vs = create_vector_store()
print("[2/2] Ready.\n")

# Identical sample to faithfulness_check.py -- the seed must not diverge.
random.seed(42)
sample = random.sample(TEST_SET, min(20, len(TEST_SET)))

_GROQ_PROVIDER   = next(p for p in PROVIDERS if p.startswith("Groq"))
_GEMINI_PROVIDER = next(p for p in PROVIDERS if p.startswith("Gemini"))
GROQ_KEY   = os.getenv("GROQ_API_KEY", "")
GOOGLE_KEY = os.getenv("GOOGLE_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
if GROQ_KEY:
    provider = _GROQ_PROVIDER
elif GOOGLE_KEY:
    os.environ["GOOGLE_API_KEY"] = GOOGLE_KEY
    provider = _GEMINI_PROVIDER
else:
    print("ERROR: Set GROQ_API_KEY or GOOGLE_API_KEY before running this script.")
    sys.exit(1)

MODEL = PROVIDERS[provider]["default_model"]
print(f"[Provider] {provider}  [Model] {MODEL}")
print("[Arm] BASELINE -- semantic-only top-4, no expansion, no rerank, no compression\n")

results = []
print("=" * 70)
print("BASELINE-ARM FAITHFULNESS ANNOTATION")
print("Mark each answer:  Y = grounded  P = partial  N = hallucinated")
print("=" * 70)

for i, test in enumerate(sample, 1):
    query = test["query"]
    print(f"\n[{i:02d}/20] Query: {query}")
    print("-" * 60)

    try:
        # The domain prefix is part of the Baseline configuration in
        # eval_metrics.py and is also applied by the deployed pipeline.
        # Omitting it here would make the arms differ by more than retrieval.
        context, _, final_docs = retrieve(
            vs, PREFIX + query, query, use_reranking=False, reranker=None,
            k=TOP_K_SEARCH, top_k_context=TOP_K_CONTEXT)
        answer, _ = generate_answer(query, context, provider=provider, model=MODEL)
    except Exception as e:
        print(f"  [ERROR] {e}")
        results.append({"query": query, "answer": "[ERROR]",
                        "context": "[ERROR]", "label": "E"})
        continue

    # Same guard as the pipeline arm: never collect a grounding label without
    # the grounds in front of the annotator.
    if not context:
        print("\nERROR: baseline retrieval returned no context. "
              "Cannot annotate grounding without it. Aborting.")
        sys.exit(1)

    print("\n-- RETRIEVED CONTEXT (full) --")
    print(context)
    print("\n-- GENERATED ANSWER --")
    print(answer)

    while True:
        label = input("\n  Is this answer grounded? [Y/N/P/skip]: ").strip().upper()
        if label in ("Y", "N", "P", "SKIP"):
            break
        print("  Please enter Y, N, P, or skip.")

    results.append({"query": query, "answer": answer, "context": context,
                    "n_chunks": len(final_docs), "label": label})
    print(f"  Recorded: {label}")

# ── Summary ──────────────────────────────────────────────────────────────────
_ABSTAIN = ("not available in documents", "दस्तावेज़ों में उपलब्ध नहीं है")
for r in results:
    r["abstention"] = any(a in r["answer"].strip().lower() for a in _ABSTAIN)

Y = sum(1 for r in results if r["label"] == "Y")
N = sum(1 for r in results if r["label"] == "N")
P = sum(1 for r in results if r["label"] == "P")
S = sum(1 for r in results if r["label"] == "SKIP")
total = len(results) - S

_scored = [r for r in results if r["label"] != "SKIP"]
_nb = [r for r in _scored if not r["abstention"]]
_nbY = sum(1 for r in _nb if r["label"] == "Y")
_nbP = sum(1 for r in _nb if r["label"] == "P")

print("\n" + "=" * 70)
print("BASELINE ANNOTATION COMPLETE")
print(f"  Grounded (Y):    {Y}/{total}")
print(f"  Partial  (P):    {P}/{total}")
print(f"  Hallucinated(N): {N}/{total}")
print(f"  Abstentions:     {len(_scored) - len(_nb)}   Answered: {len(_nb)}/{total}")
print(f"\n  Faithfulness (all items):   {100*(Y + 0.5*P)/total:.1f}%")
if _nb:
    print(f"  Faithfulness (answered):    {100*(_nbY + 0.5*_nbP)/len(_nb):.1f}%  (n={len(_nb)})")
print(f"  Fully-grounded answer yield: {_nbY}/{total}")
print("=" * 70)

with open(result("faithfulness_baseline_results.json"), "w", encoding="utf-8") as f:
    json.dump({
        "_PROVENANCE": {
            "arm": "BASELINE (semantic-only top-4, no expansion/rerank/compression)",
            "annotator": "HUMAN (interactive annotation via faithfulness_baseline.py)",
            "generator": f"{provider} / {MODEL}",
            "sample": "20 queries, random.seed(42) over eval_metrics.TEST_SET",
            "pairs_with": "faithfulness_results.json (pipeline arm)",
        },
        "summary": {
            "Y": Y, "N": N, "P": P, "skipped": S, "total": total,
            "faithfulness_pct": round(100*(Y+0.5*P)/total, 2) if total else 0,
            "abstentions": len(_scored) - len(_nb),
            "answered": len(_nb),
            "faithfulness_pct_excluding_abstentions": (
                round(100*(_nbY + 0.5*_nbP)/len(_nb), 2) if _nb else 0),
            "fully_grounded_answer_yield": f"{_nbY}/{total}",
        },
        "annotations": results,
    }, f, indent=2, ensure_ascii=False)

print("\nSaved -> faithfulness_baseline_results.json")
print("Compare against faithfulness_results.json; see report.tex Section 4.7.")
