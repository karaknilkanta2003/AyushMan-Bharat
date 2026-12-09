"""
faithfulness_study.py
=====================
Three-arm paired comparative grounding study over the full evaluation test set.

This is the generation half of the study reported in report.tex Section 4.7.
It produces, for every question, one (context, answer) pair per arm. Labelling
is a separate step (faithfulness_analyze.py holds the labels and statistics).

ARMS -- the only factor that varies is the retrieval stage
  A  baseline       dense top-4 by L2, no expansion, no reranking, no compression
                    (identical to the "Baseline" config in eval_metrics.py)
  B  baseline+exp   as A, but the search string uses the live LLM expansion.
                    Isolates query expansion from the retrieval architecture,
                    the same confound that forced the expansion-matched config
                    in the retrieval benchmark.
  C  pipeline       the full deployed retrieve_context: hybrid BM25 + dense,
                    RRF fusion, cross-encoder rerank, cosine compression

SYMMETRY CONTRACT -- everything below is identical across arms:
  * the same questions, in the same order
  * the same provider, model and temperature
  * the same domain prefix "Ayushman Bharat PM-JAY " on the search string.
    Omitting it from one arm invalidated an earlier version of this study: it
    changed 17 of 20 retrieved contexts and handicapped the baseline.
  * the same _MAX_CONTEXT_CHARS cap on the final context
  * the same generate_answer() call and the same [NO_INFO] normalisation, so a
    refusal cannot even be spelled differently between arms

RATE LIMITS -- generate_answer() catches API exceptions internally and RETURNS
them as answer text ("[warning] API quota exceeded..."), so an exception-based
retry never fires. This script detects that sentinel explicitly. The Groq free
tier allows 200,000 tokens/day and a full run of this study costs roughly
360,000, so the run is checkpointed after every question and can be resumed
with --resume once quota returns.

USAGE
  python faithfulness_study.py                    # all questions, all arms
  python faithfulness_study.py --limit 20         # first 20 questions
  python faithfulness_study.py --arms A,C         # skip the expansion arm
  python faithfulness_study.py --resume           # continue an interrupted run
  python faithfulness_study.py --out my_run.json  # alternate output file
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import os, sys, json, time, argparse

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_OUT = result("faithfulness_study_raw.json")
PREFIX = "Ayushman Bharat PM-JAY "     # applied to the SEARCH string only
FAIL = "⚠"                         # generate_answer's error-answer sentinel
ARM_NAMES = {"A": "A_baseline", "B": "B_baseline_exp", "C": "C_pipeline"}


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=None,
                    help="use only the first N questions (default: all)")
    ap.add_argument("--arms", default="A,B,C",
                    help="comma-separated subset of A,B,C (default: all three)")
    ap.add_argument("--out", default=DEFAULT_OUT, help=f"output file (default: {DEFAULT_OUT})")
    ap.add_argument("--resume", action="store_true",
                    help="continue an interrupted run, keeping completed items")
    ap.add_argument("--pace", type=float, default=8.0,
                    help="seconds to wait between questions (default: 8)")
    ap.add_argument("--tries", type=int, default=5,
                    help="attempts per generation before giving up (default: 5)")
    return ap.parse_args()


def main():
    args = parse_args()
    arms = [a.strip().upper() for a in args.arms.split(",") if a.strip()]
    assert all(a in ARM_NAMES for a in arms), f"unknown arm in {arms}"

    print("[1/3] Loading pipeline and vector store...", flush=True)
    from rag_pipeline import (create_vector_store, generate_answer, retrieve_context,
                              expand_query, PROVIDERS, _MAX_CONTEXT_CHARS)
    from eval_metrics import TEST_SET, retrieve, TOP_K_SEARCH, TOP_K_CONTEXT

    vs = create_vector_store()

    # The full test set, in its declared order -- no sampling, so the study
    # covers every question the retrieval benchmark is scored on.
    questions = [t["query"] for t in TEST_SET]
    if args.limit:
        questions = questions[:args.limit]

    if os.getenv("GROQ_API_KEY"):
        provider = next(p for p in PROVIDERS if p.startswith("Groq"))
    elif os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
        os.environ.setdefault("GOOGLE_API_KEY",
                              os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))
        provider = next(p for p in PROVIDERS if p.startswith("Gemini"))
    else:
        print("ERROR: set GROQ_API_KEY or GOOGLE_API_KEY before running.")
        sys.exit(1)
    model = PROVIDERS[provider]["default_model"]
    print(f"[2/3] Provider: {provider}   Model: {model}", flush=True)

    # ---- resume support -----------------------------------------------------
    data = {"_meta": {}, "arms": {ARM_NAMES[a]: {} for a in arms}}
    if args.resume and os.path.exists(args.out):
        data = json.load(open(args.out, encoding="utf-8"))
        for a in arms:
            data["arms"].setdefault(ARM_NAMES[a], {})
        done = sum(1 for a in arms for q in data["arms"][ARM_NAMES[a]]
                   if not data["arms"][ARM_NAMES[a]][q]["answer"].startswith(FAIL))
        print(f"      resuming: {done} arm-answers already complete", flush=True)

    data["_meta"] = {
        "study": "Three-arm paired comparative grounding study",
        "questions": len(questions),
        "arms": {ARM_NAMES[a]: d for a, d in (
            ("A", "dense top-4 by L2, no expansion, no rerank, no compression"),
            ("B", "as A, search string uses the live LLM expansion"),
            ("C", "full deployed retrieve_context: BM25+RRF+rerank+compress"))
            if a in arms},
        "generator": f"{provider} / {model}",
        "search_prefix": PREFIX,
        "max_context_chars": _MAX_CONTEXT_CHARS,
        "source": "eval_metrics.TEST_SET, full set in declared order",
        "note": ("expand_query is not reproducible even at temperature=0, so arms B "
                 "and C may receive different expansions for the same question"),
    }

    def finish(query, context):
        """Cap, generate, normalise -- identical for every arm."""
        context = (context or "")[:_MAX_CONTEXT_CHARS]
        if not context.strip():
            return "Not available in documents.", context
        ans = FAIL + " not attempted"
        for attempt in range(args.tries):
            try:
                ans, _ = generate_answer(query, context, provider=provider, model=model)
            except Exception as e:
                ans = f"{FAIL} exception {type(e).__name__}: {str(e)[:120]}"
            if not ans.startswith(FAIL):
                if ans.strip() == "[NO_INFO]" or "not available in documents" in ans.lower():
                    ans = "Not available in documents."
                return ans, context
            wait = 20 * (attempt + 1)
            print(f"        rate-limited, retry {attempt+1}/{args.tries} in {wait}s",
                  flush=True)
            time.sleep(wait)
        return ans, context

    def save():
        json.dump(data, open(args.out, "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)

    print(f"[3/3] {len(questions)} questions x {len(arms)} arms "
          f"= {len(questions)*len(arms)} answers\n", flush=True)

    for qi, q in enumerate(questions, 1):
        print(f"[{qi:02d}/{len(questions)}] {q[:60]}", flush=True)
        for a in arms:
            arm = ARM_NAMES[a]
            prev = data["arms"][arm].get(q)
            if prev and not prev["answer"].startswith(FAIL):
                print(f"    {a}: cached", flush=True)
                continue
            try:
                if a == "A":
                    ctx, _, docs = retrieve(vs, PREFIX + q, q, False, None,
                                            k=TOP_K_SEARCH, top_k_context=TOP_K_CONTEXT)
                    exp, n = None, len(docs)
                elif a == "B":
                    exp = expand_query(q, provider=provider, model=model)
                    ctx, _, docs = retrieve(vs, PREFIX + exp, q, False, None,
                                            k=TOP_K_SEARCH, top_k_context=TOP_K_CONTEXT)
                    n = len(docs)
                else:
                    ctx, _s, chunks, exp, _c = retrieve_context(
                        q, vs, provider=provider, model=model, use_multi_query=False)
                    n = len(chunks)
            except Exception as e:
                print(f"    {a}: RETRIEVAL ERROR {type(e).__name__}: {str(e)[:100]}",
                      flush=True)
                continue

            ans, ctx = finish(q, ctx)
            data["arms"][arm][q] = {"query": q, "answer": ans, "context": ctx,
                                    "n_chunks": n, "expansion": exp}
            status = "FAILED" if ans.startswith(FAIL) else \
                     ("abstained" if ans.startswith("Not available") else "ok")
            print(f"    {a}: {status:9s} ctx={len(ctx):5d} ans={len(ans):4d}", flush=True)
            save()          # checkpoint after every arm-answer
        time.sleep(args.pace)

    save()
    print(f"\nSaved -> {args.out}")
    for a in arms:
        arm = ARM_NAMES[a]
        rs = list(data["arms"][arm].values())
        bad = [r["query"][:40] for r in rs if r["answer"].startswith(FAIL)]
        ab = sum(1 for r in rs if r["answer"].startswith("Not available"))
        print(f"  {arm:16s} {len(rs):3d} answers  abstentions={ab:3d}  failures={len(bad)}")
    total_bad = sum(1 for a in arms for r in data["arms"][ARM_NAMES[a]].values()
                    if r["answer"].startswith(FAIL))
    if total_bad:
        print(f"\n{total_bad} answers failed (likely daily token quota). "
              f"Re-run with --resume once quota returns.")


if __name__ == "__main__":
    main()
