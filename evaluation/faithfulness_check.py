"""
faithfulness_check.py
======================
Faithfulness annotation tool (interactive human annotation).
Loads 20 random queries from the test set, runs the full retrieval pipeline,
calls the LLM to generate an answer, then prompts you to mark each as:
  Y = answer is fully grounded in the retrieved context
  N = answer contains unsupported or hallucinated claims
  P = answer is partially grounded

Saves results to faithfulness_results.json.
No evaluation metrics — pure human annotation.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import os, sys, json, random
os.environ["TRANSFORMERS_VERBOSITY"]     = "error"
os.environ["TOKENIZERS_PARALLELISM"]     = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

# ── Load pipeline ────────────────────────────────────────────────────────────
print("[1/2] Loading pipeline and vector store...")
from rag_pipeline import create_vector_store, process_query, PROVIDERS
vs = create_vector_store()
print("[2/2] Ready.\n")

# ── Sample 20 queries from eval TEST_SET ────────────────────────────────────
from eval_metrics import TEST_SET
random.seed(42)
sample = random.sample(TEST_SET, min(20, len(TEST_SET)))

# ── LLM provider setup ──────────────────────────────────────────────────────
# Provider labels must be the exact PROVIDERS keys; get_llm() matches on them.
_GROQ_PROVIDER   = next(p for p in PROVIDERS if p.startswith("Groq"))
_GEMINI_PROVIDER = next(p for p in PROVIDERS if p.startswith("Gemini"))

GROQ_KEY = os.getenv("GROQ_API_KEY", "")
# get_llm() reads GOOGLE_API_KEY; accept the common GEMINI_API_KEY alias too.
GOOGLE_KEY = os.getenv("GOOGLE_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
if GROQ_KEY:
    provider = _GROQ_PROVIDER
elif GOOGLE_KEY:
    os.environ["GOOGLE_API_KEY"] = GOOGLE_KEY
    provider = _GEMINI_PROVIDER
else:
    print("ERROR: Set GROQ_API_KEY or GOOGLE_API_KEY in environment before running this script.")
    sys.exit(1)
MODEL = PROVIDERS[provider]["default_model"]
print(f"[Provider] {provider}  [Model] {MODEL}\n")

# ── Annotation loop ─────────────────────────────────────────────────────────
results = []
print("=" * 70)
print("MANUAL FAITHFULNESS ANNOTATION")
print("For each query, you will see the retrieved context and the LLM answer.")
print("Mark each answer:  Y = grounded  N = hallucinated  P = partial")
print("=" * 70)

for i, test in enumerate(sample, 1):
    query = test["query"]
    print(f"\n[{i:02d}/20] Query: {query}")
    print("-" * 60)

    try:
        answer, sources, debug_info = process_query(
            query,
            vs,
            provider=provider,
            use_multi_query=False,
        )
        context = debug_info.get("context")
    except Exception as e:
        print(f"  [ERROR] {e}")
        results.append({"query": query, "answer": "[ERROR]", "context": "[ERROR]", "label": "E"})
        continue

    # A grounding judgement is meaningless without the context in front of the
    # annotator, so refuse to collect labels rather than record unsupported ones.
    if not context:
        print("\nERROR: process_query returned no 'context' in debug_info. "
              "Cannot annotate grounding without it. Aborting.")
        sys.exit(1)

    print("\n-- RETRIEVED CONTEXT (full) --")
    print(context)
    print("\n-- GENERATED ANSWER --")
    print(answer)
    print(f"-- SOURCES: {sources[:3]}")

    while True:
        label = input("\n  Is this answer grounded? [Y/N/P/skip]: ").strip().upper()
        if label in ("Y", "N", "P", "SKIP"):
            break
        print("  Please enter Y, N, P, or skip.")

    results.append({
        "query":   query,
        "answer":  answer,
        "context": context,
        "sources": sources,
        "label":   label,
    })
    print(f"  Recorded: {label}")

# ── Summary ──────────────────────────────────────────────────────────────────
_ABSTAIN = ("not available in documents", "\u0926\u0938\u094d\u0924\u093e\u0935\u0947\u091c\u093c\u094b\u0902 \u092e\u0947\u0902 \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u0939\u0940\u0902 \u0939\u0948")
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
print("ANNOTATION COMPLETE")
print(f"  Grounded (Y):    {Y}/{total}  ({100*Y/total:.1f}%)")
print(f"  Partial  (P):    {P}/{total}  ({100*P/total:.1f}%)")
print(f"  Hallucinated(N): {N}/{total}  ({100*N/total:.1f}%)")
print(f"  Skipped:         {S}")
print(f"  Abstentions:     {len(_scored) - len(_nb)}  (excluded from the second score)")
print(f"\n  Human Faithfulness Score: {100*(Y + 0.5*P)/total:.1f}%")
if _nb:
    print(f"  Excluding abstentions:    {100*(_nbY + 0.5*_nbP)/len(_nb):.1f}%  (n={len(_nb)})")
print("=" * 70)

with open(result("faithfulness_results.json"), "w", encoding="utf-8") as f:
    json.dump({
        "_PROVENANCE": {
            "annotator": "HUMAN (interactive annotation via faithfulness_check.py)",
            "generator": f"{provider} / {MODEL}",
            "retrieval_config": "use_multi_query=False, hybrid+RRF+rerank+compression",
            "sample": "20 queries, random.seed(42) over eval_metrics.TEST_SET",
        },
        "summary": {
            "Y": Y, "N": N, "P": P, "skipped": S, "total": total,
            "human_faithfulness_pct": round(100*(Y+0.5*P)/total, 2) if total > 0 else 0,
            "abstentions": len(_scored) - len(_nb),
            "human_faithfulness_pct_excluding_abstentions": (
                round(100*(_nbY + 0.5*_nbP)/len(_nb), 2) if _nb else 0),
        },
        "annotations": results
    }, f, indent=2, ensure_ascii=False)

print("\nResults saved -> faithfulness_results.json")
print("Copy the score into Section 4.6 of report.tex, and update its provenance")
print("paragraph: the committed run was LLM-annotated, this one is human-annotated.")
