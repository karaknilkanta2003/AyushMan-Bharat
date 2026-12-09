# Engineering Log — an audit of this project's own claims

> Companion to `README.md` (what the system is) and `report.pdf` (the full write-up).
> This file records **what was wrong, how it was found, what changed, and what the change
> measured** — including the changes that made a number worse.

---

## How to read this

| You have | Read |
|---|---|
| 30 seconds | [The one-paragraph version](#the-one-paragraph-version) |
| 3 minutes | that, plus [the summary table](#summary-of-every-change) |
| an interview | add [the circularity test](#the-circularity-test-is-the-headline-metric-marking-its-own-homework) and [Questions you should expect](#questions-you-should-expect) |

---

## The one-paragraph version

This project's headline claim was that a hybrid BM25 + dense retrieval pipeline improves
Context Relevance by 12.1% over a dense-only baseline. Auditing it produced **fourteen fixes, six of them defects in the measurement itself**, and
**five published claims were withdrawn**. The most instructive: **the BM25 tokeniser was
splitting on whitespace, so `PM-JAY,` and `PM-JAY` were different terms** — the sparse channel
existed to catch acronyms an encoder never saw, and was dropping exactly those terms to
punctuation. A second, found later from a user-reported refusal, was that **the cross-encoder
preferred scheme boilerplate to the chunk that answered the question**, for the same reason.

**The headline now stands at +11.6% (*p* = 0.000066)** — higher than the original 12.1% claim on
its *p*-value, lower on its point estimate, and materially better supported. Both fixes cost a
claim: the tokeniser correction cost Alignment its significance, and the re-ranking correction
cost Context Relevance against the baseline. Both are reported rather than buried, and both were
kept because they were right on their merits, not because of what they did to a number.

The surviving result was then tested three further ways: with effect sizes and confidence
intervals rather than bare *p*-values, on a held-out half of the queries that played no part in
choosing the hyperparameters, and re-graded by encoders that took no part in retrieval.

---

## Summary of every change

| # | Issue | Status | What it measured |
|---|---|---|---|
| 1 | BM25 tokenised on whitespace; punctuation-attached terms never matched | **Fixed** | Context Relevance +12.1% → **+13.0%**, *p* 0.00013 → **0.000009**. Alignment **lost** significance (0.040 → 0.080) |
| 2 | Only *p*-values reported; no effect size, no interval | **Fixed** | Headline is *d* = 0.62 (medium), 95% CI **[+6.4%, +17.9%]**. Null metrics have CIs up to **±37%** — underpowered, not "no effect" |
| 3 | τ and *K* chosen on the same 50 queries the result was reported on | **Fixed** | Effect holds at **+12.2% (*p* = 0.0015)** on 25 held-out queries. The dev-only rule now selects τ = 0.40, **not** the adopted 0.30 — that agreement is withdrawn |
| 4 | Shared-pool grading is not comparable across benchmark runs | **Documented** | Four configs returned **byte-identical contexts** yet their NDCG moved on 7–12 queries |
| 5 | Headline metrics graded by the retrieval encoder itself | **Tested** | See [the circularity test](#the-circularity-test-is-the-headline-metric-marking-its-own-homework) |
| 6 | Dependencies entirely unpinned, contradicting the reproducibility claim | **Fixed** | 17 packages pinned to the versions every number was produced with |
| 7 | No CI | **Fixed** | GitHub Actions runs 69 regression tests + both analyses on every push |
| 8 | README implied human annotation; labels are LLM-assigned | **Fixed + verified** | Stated explicitly; author then blind-annotated 40 items — **κ = 0.669**; 4 of 5 hallucinations confirmed, and on the fifth the LLM was *stricter* than the human |
| 9 | `app.py` was a 551-line monolith, ~280 lines of inline CSS | **Fixed** | **551 → 279 lines**; CSS extracted byte-identically |
| 10 | Flat layout; 30-odd files at the repository root | **Fixed** | Split into `src/`, `evaluation/`, `results/`, `tests/`, with paths resolved from `__file__` so scripts run from any directory |
| 11 | Repo unusable without a 186 MB Drive download | **Fixed** | 14 MB index tracked — `git clone && streamlit run src/app.py` works, and cloud deploy becomes possible |
| 12 | Restructure leaked absolute paths into a tracked file, and the worksheet generator claimed to destroy work it had kept | **Fixed** | Both pinned by tests that were verified to *fail* against the buggy revision |
| 13 | Cross-encoder promoted scheme boilerplate over the chunk that answered the question | **Fixed** | `[NO_INFO]` on "how to apply?" resolved; Keyword Recall vs baseline +12.3% → **+15.7% (*p*=0.042)**, at the cost of Context Relevance |
| 14 | `sys.stdout` is cp1252 on Windows; prints inside `except` blocks crashed and silently disabled features | **Fixed** | Multi-query had been degrading to single-query without saying so |

Regression tests: **16 → 69**, one per defect, all passing.

---

## The sparse channel was discarding the terms it existed to catch

**Symptom.** `build_bm25_index` tokenised with `text.lower().split()`. Whitespace splitting
leaves punctuation attached to the token.

**Why it mattered more than a normal tokeniser bug.** The stated architectural justification
for BM25 is that it is *"robust on acronym-dense text (EHCP, SHA, TMS) an encoder never saw in
training"*. In policy prose those acronyms appear mid-sentence, almost always followed by a
comma or full stop. So the terms BM25 was there to catch were precisely the terms it dropped:

```
document  "Under AB PM-JAY, the cover is Rs. 5 lakh."
query     "What is the PM-JAY cover in lakh?"

before    MATCHED: ['is', 'the', 'cover']                LOST: ['pm-jay', 'lakh', ...]
after     MATCHED: ['pm-jay','pm','jay','cover','lakh']  LOST: []
```

The only surviving matches were two stopwords and one common word. The channel was doing far
less work than the architecture claimed.

**Fix.** One `bm25_tokenize()` shared by index and query — normalising one side only would
remove the term from the vocabulary they share, which is the shape of the original bug, so a
test pins that both call it. Punctuation-safe boundaries keeping internal hyphens; hyphenated
tokens also emitting their parts; thousands separators stripped inside numbers; stopwords
removed. Two deliberate restrictions, both tested: **negations kept** (`no`/`not`/`nor` — in a
corpus where exclusions are the answer, they are not noise) and **ALL-CAPS acronyms never
plural-folded**, so `EHCPS` survives.

**What it measured — including the cost.**

| | Before | After |
|---|---|---|
| Context Relevance vs legacy | +12.1%, *p* = 0.00013 | **+13.0%, *p* = 0.000009** |
| Keyword Recall vs baseline | +10.2%, *p* = 0.169 | +12.3%, *p* = 0.068 |
| **Alignment vs legacy** | +5.9%, *p* = 0.040 *(nominal)* | **+4.3%, *p* = 0.080 *(not significant)*** |
| **Alignment vs baseline** | +7.9%, *p* = 0.011 *(survived Bonferroni)* | **+6.3%, *p* = 0.032 *(nominal only)*** |

Alignment fell on all three contrasts and lost significance twice, so **a fourth claim was
withdrawn**. One plausible mechanism is that better lexical matching gives BM25 more pull in the
fusion, favouring chunks matching the query's *terms* over the ideal answer's *meaning* — that
is an untested hypothesis, offered as one. The change is kept on correctness grounds, not
because it improved a metric.

---

## Shared-pool grading is not comparable across runs

An earlier defect was corrected by grading every configuration against a shared candidate pool.
That correction is right *within* a run and introduces a limitation *between* runs, which is
recorded here rather than left for a reader to find.

Percentile boundaries are computed over the union of every configuration's pool. Change what
any one configuration retrieves and the boundaries move, regrading configurations that did not
change at all. The tokeniser fix demonstrates it cleanly — it touches only the ten `Upgraded`
configurations, and the four legacy ones never call BM25:

```
Full System    CtxRelev / Align / KwRecall   identical=True   differing=0
               NDCG@4                        identical=False  differing=7
Baseline       CtxRelev / Align / KwRecall   identical=True   differing=0
               NDCG@4                        identical=False  differing=7
w/o Reranking  NDCG@4                        identical=False  differing=12
```

Everything computed from the context string is unchanged, so those configs **provably retrieved
identical chunks** — yet their pool-graded metrics moved. This is the mirror image of the
original defect: there, per-configuration grading destroyed comparability *within* a run; here,
shared-pool grading destroys it *across* runs. Compare Context Precision and NDCG only within a
run.

---

## Better statistics: what a *p*-value was hiding

**The problem.** Every result was a bare *p*-value. A *p*-value answers "is this
distinguishable from zero" and says nothing about magnitude — which is exactly how the
withdrawn +24.6% claim happened.

**Added** (`evaluation/significance_tests.py`): paired Cohen's *d* and a percentile bootstrap CI that
resamples *queries*, since the pairing is the unit of analysis.

| Metric | *d* | 95% CI | Reading |
|---|---|---|---|
| Context Relevance | **+0.62** medium | **[+6.4%, +17.9%]** | real, and sizeable |
| Alignment | +0.27 small | [−0.0%, +9.2%] | *just* includes zero |
| Context Precision | −0.03 | **[−20.0%, +21.7%]** | no evidence either way |
| NDCG@4 | +0.05 | **[−18.6%, +37.4%]** | no evidence either way |

**The point most people miss.** The old write-up called the null metrics *"indistinguishable
from zero"*. The intervals show that is the wrong claim: an interval of ±24% is not evidence of
no effect, it is **no evidence in either direction** — the benchmark is underpowered for those
metrics. Those two statements imply opposite next steps: "stop measuring it" versus "measure it
on more queries."

---

## Held-out validation: the hyperparameters were fitted on the reporting set

**The problem.** The τ sweep, the *K* sweep and the headline contrast were all computed on the
same 50 queries. Choosing a value on a set and reporting a result on that set means the effect
absorbs whatever part of the sweep's best value was noise. The grounding study already holds out
28 of 45 questions; the retrieval benchmark held out nothing — an inconsistency in the project's
own standards.

**Fix** (`evaluation/heldout_validation.py`): a seeded 25/25 split. Hyperparameters are selected on **dev**
under a stated rule; the contrast is reported on **test** only. It re-runs no retrieval — it
partitions the saved per-query arrays, so it costs under a second.

```
selecting tau on DEV by the report's stated crossover rule
    tau=0.40   <-- selected
  DEV  Context Relevance vs Full System: +15.7%  p=0.0014
  TEST Context Relevance vs Full System: +17.5%  p=0.000131   <-- held out

adopted configuration (tau=0.30) on the held-out half
  TEST Context Relevance vs Full System: +12.2%  p=0.001450
```

Two things worth saying out loud, and the first has changed:

1. **The rule now selects τ = 0.40, not the adopted τ = 0.30.** Before the re-ranking fix it
   selected 0.30, and that agreement was reported here as a point in the method's favour. It no
   longer holds, so the claim is withdrawn. τ = 0.30 is still adopted on the stated grounds —
   keyword coverage matters more than cosine focus in this domain — but that is a judgement the
   data no longer independently reproduces.
2. **Dev and test agree closely**, +15.7% against +17.5% for the selected value, and the adopted
   τ = 0.30 holds at +12.2% on the held-out half. Close agreement is the signature of a sweep
   that was *not* fitting noise.

On the held-out half, Alignment is **+2.7% (*p* = 0.44)** — independently confirming the
withdrawal above.

**What it cannot fix,** and the script's docstring says so: the split is applied after the fact
and cannot undo that the configuration was originally chosen while looking at all 50 queries. It
is weaker than splitting before the first sweep, and stronger than nothing.

---

## The circularity test: is the headline metric marking its own homework?

**The objection.** Both pre-specified metrics are cosine similarities computed with
`all-mpnet-base-v2` — the same model that performs dense retrieval, and the same model whose
similarity the compression stage maximises when it selects sentences. The pipeline is partly
graded on the quantity it optimises.

On its own that would be a weak objection. What makes it worth testing is the pattern: **every
metric that shows a significant effect is an mpnet cosine, and every metric that does not share
the encoder shows nothing.** Two explanations fit — the encoder-based metrics are more
sensitive, or they are partly circular — and only an independent grader separates them.

**Method** (`evaluation/independent_grading.py`): `eval_metrics.py` now saves every assembled context
verbatim, so the contexts can be re-scored without re-running retrieval. The evidence is held
fixed and only the ruler changes: re-embed with **LaBSE** (different architecture, trained on
translation ranking) and **MiniLM-L6** (a much smaller distilled model). Neither took any part
in retrieval, compression, or the original grading.

**Result — the effect survives.** Context Relevance, same contrasts, three graders:

| Contrast | mpnet *(did the retrieval)* | LaBSE *(independent)* | MiniLM-L6 *(independent)* |
|---|---|---|---|
| Upgraded vs Full System | +11.6%, *p* = 0.000066 | **+13.1%, *p* = 0.0010** | **+10.0%, *p* = 0.0022** |
| Upgraded vs Baseline | +5.7%, *p* = 0.046 | **+18.9%, *p* = 0.000013** | **+11.4%, *p* = 0.00094** |
| w/o Reranking vs Full System | −7.4%, *p* = 0.00056 | **−10.6%, *p* = 0.00087** | **−11.9%, *p* = 0.000049** |

All three agree in sign, in rough magnitude, and in significance under the corrected
α = 0.025 — including the cross-encoder ablation, where removing the re-ranker *hurts* by an
even larger margin under both independent graders. **Circularity does not explain the headline
result.** Had the effect been an artefact of grading the pipeline with its own encoder, it
should have shrunk or vanished when the encoder was swapped; instead it is, if anything,
slightly larger against the Baseline.

Absolute cosine values differ substantially between encoders (LaBSE sits near 0.32–0.36 where
mpnet sits near 0.51–0.58). That is expected — cosine scales are not comparable across models —
and is why only the paired within-encoder contrast is interpreted, never the raw level.

**Alignment does not survive, consistently.** Against Full System it is non-significant under
both independent graders (*p* = 0.250 LaBSE, *p* = 0.349 MiniLM), agreeing with the mpnet result
(*p* = 0.080) and with the held-out estimate (*p* = 0.70). Against the Baseline the three graders
disagree — *p* = 0.032, 0.006, 0.039 — which is itself the finding: a result that changes status
depending on the measuring instrument is not robust, and the withdrawal stands.

---

## Inter-annotator agreement: checking the LLM judge

**The objection.** The 135 grounding labels were assigned by an LLM, so the generator and the grader
are the same class of system. Nothing independent had checked them.

**Method.** The author blind-annotated a stratified sample of **40 of 135** — all 5 hallucinations,
all 10 partials, a seeded draw of 25 fully-grounded. `evaluation/annotation_worksheet.py` withholds both the
label and its justification, and two regression tests assert that it does: an annotator shown a
proposed label mostly reproduces it, and the statistic would then measure anchoring, not agreement.

```
CONFUSION MATRIX (rows = human, cols = LLM)
              LLM Y   LLM P   LLM N   total
  human Y        22       3       0      25
  human P         3       7       1      11
  human N         0       0       4       4
```

| | |
|---|---|
| Exact agreement | **33/40 = 82.5%** |
| Cohen's κ | **0.669** (substantial) |
| Disagreements involving a hallucination | **1** |
| Faithfulness over the sample, human vs LLM | 0.763 vs 0.750 |

**Three things matter more than the headline κ.**

1. **Four of five hallucinations confirmed; on the fifth the human was more lenient.** The answer
   adds a State scheme's tiered cover (Rs 2.5 / Rs 4 lakh) to the correct Rs 5 lakh PM-JAY figure.
   The LLM called it a hallucination; the human adjudicated it as partial, on the grounds that the
   figures are present in the context rather than invented. **The direction matters**: the standing
   worry about an LLM grading another LLM is that it will be soft, and on the one substantive
   disagreement it was the *stricter* rater. That is the opposite of the failure mode people expect.
2. **The remaining six disagreements are symmetric.** All are `Y`↔`P` and split three each way, so
   they leave the aggregate essentially untouched. The raters differ on where "partially grounded"
   begins, not in overall strictness — a systematic difference would have shown as a lopsided
   off-diagonal.
3. **This does not make the labels human-assigned,** and they are not described that way. 95 of 135
   remain LLM-only. What it establishes is narrower: on the subset carrying the argument, an
   independent human reader reached the same verdicts.

**Why κ rather than raw agreement:** the labels are ~85% Y, so two annotators who both guessed "Y"
every time would agree ~72% while sharing no judgement at all. Four tests pin that κ punishes
exactly that rater.

---

## The re-ranker preferred boilerplate to the answer

**Reported symptom.** Asking the app "how to apply?" returned `[NO_INFO]`.

**The refusal was correct.** The context it was handed was entirely scheme description — *"AB
PM-JAY is a flagship health assurance scheme"*, *"About NHA"* — and contained no answer. The fault
was upstream.

**The corpus does contain the answer.** 44 chunks mention enrolment, 24 card creation, and two name
`beneficiary.nha.gov.in`, the actual self-registration portal. So this was retrieval, not coverage.

**Where it broke.** The cross-encoder ranked boilerplate above the answer:

```
 0. +4.106       "AB PM-JAY - Designed to create demand-driven..."  -> KEPT
 1. +3.683       "Guidelines for Utilisation of Claim Revenues..."  -> KEPT
 2. +2.969       "1.1 About NHA ..."                                -> KEPT
 3. +2.930       "Introduction - NHA is the apex body..."           -> KEPT
 6. +2.110 [REL] "Enrolment Process - continuous enrolment..."      <- the answer, discarded
```

0 of 4 relevant chunks survived. Every chunk here is *about* PM-JAY, so the boilerplate is saturated
with the scheme name — which the question also contains — and wins on overlap.

**This is the report's own finding, in a component it had not been attributed to.** The report says
of query expansion: *"those tokens don't discriminate between chunks; they just pull the query
toward the corpus centroid, which IS the boilerplate."* The cross-encoder proves susceptible to
exactly the same thing.

**Fix.** `rerank_query()` strips the scheme name for cross-encoder scoring only, with a guard so
that "What is PM-JAY?" does not become "What is". Retrieval is untouched: BM25 still searches the
original wording, the dense side the expanded query.

**Measured, and it is a trade.**

| | Before | After |
|---|---|---|
| Keyword Recall vs Baseline | +12.3%, *p* = 0.068 | **+15.7%, *p* = 0.042** |
| NDCG@4 vs Baseline | +11.3% | **+20.0%** |
| Keyword Recall vs Full System | −1.1% | **+1.9%** (sign flip) |
| **Context Relevance vs Full System** | +13.0%, *p* = 0.000009 | **+11.6%, *p* = 0.000066** |
| **Context Relevance vs Baseline** | +7.0%, *p* = 0.019 *(Bonferroni)* | **+5.7%, *p* = 0.046 *(nominal)*** |

The metrics that improved are graded against hand-written keywords and ideal answers. The one that
fell is `cos(query, context)` where the query contains "PM-JAY", so it partly rewards the very
boilerplate this removes.

**But that explanation is only partly supported, and the log says so.** Under the independent
graders the picture is mixed too: LaBSE rose (+11.8% → +13.1%) while MiniLM-L6 fell
(+13.3% → +10.0%). If the decline were purely an artefact of mpnet's own bias, both independent
graders should have risen. One did and one did not, so the honest position is that the fix trades
some cosine focus for lexical coverage, and the reason is not settled.

**A fifth claim withdrawn.** Context Relevance against the Baseline no longer survives Bonferroni.

**Verified end-to-end.** The answer now names the Ayushman App and `beneficiary.nha.gov.in`, and
carries the "senior-citizen" scope from the context — so it is correctly scoped rather than a
scheme-scope error. Worth noting: the corpus has no general citizen-facing application procedure at
all, only the 70+ Vay Vandana path and state enrolment-campaign case studies.

---

## A cp1252 console was silently disabling features

`sys.stdout` defaults to cp1252 on Windows, and roughly forty diagnostic prints here interpolate
model or corpus text. Several sit inside `try` blocks.

`generate_multiple_queries` emitted a variant containing U+2011, a non-breaking hyphen. Printing it
raised `UnicodeEncodeError`, the handler caught it, and **multi-query fell back to a single query**
while reporting nothing worse than `[MultiQuery ERROR]`. The app had been running without
multi-query.

Both streams are now reconfigured to UTF-8. This is the third instance of the same class this
session, after the translation error handler and the diagnostic that crashed during the translation
investigation: **a `print` inside an exception handler turning a working feature into a silent
no-op.**

---

## What is still open

Listed because an unstated gap is worse than a known one.

- **Human annotation of the remaining 95 items.** 40 of the 135 have been blind-annotated by the
  author (κ = 0.669; see above). The other 95 remain LLM-only, and a *second* annotator — someone
  other than the author — would be stronger still.
- **The grounding study is underpowered** by roughly an order of magnitude — it needs ~160–400
  questions, not 45.
- **No encoder ablation for *retrieval*.** `all-mpnet-base-v2` is asserted, never compared
  against BGE / E5 / GTE. The independent-grading work above changes the *grader*, not the
  *retriever*; those are different experiments.
- **RRF `k = 60` is untuned and the fusion is unweighted.** With ranked lists of ~10 items,
  `1/61` versus `1/70` is nearly flat, so most rank signal is discarded by construction.
- **Chunking 800/200 is asserted, never ablated**, while τ and *K* got full sweeps.
- **The quality filter drops 14.4% of chunks** on regex heuristics with no measurement of what
  was lost.
- **The scope-qualifier gate is a regex, not a classifier.** Since 100% of observed
  hallucinations are scheme-scope errors, a chunk-level classifier tagging each chunk with its
  governing scheme is the highest-value remaining ML change — and the one that would move this
  from "retrieval plumbing, well evaluated" to "diagnosed a failure mode and trained a model to
  fix it."

---

## Questions you should expect

**"Your labels are one LLM grading another."**
Correct, and `faithfulness_labels.json` says so in its `_annotator` field. Mitigations: every
label carries a written justification, so the annotation is auditable rather than a bare score;
labels are data, not code, so a human pass re-scores through the same analysis with no code
change. It is listed as a limitation, and an independent human pass is the top outstanding item.

**"n = 45 and nothing in the grounding study is significant."**
Stated before being asked. 37 of 45 items tie between arms, and ties carry no information in a
paired test; reaching significance at this effect size needs roughly 160–400 questions. The
study is underpowered by about an order of magnitude and no amount of re-annotating these 45
changes that.

**"Isn't fixing the tokeniser just tuning until the number went up?"**
The opposite, and this is the strongest answer here: the fix **cost a metric its significance**
and forced withdrawing a fourth claim. It was kept because a sparse channel that drops `pm-jay`
is broken regardless of what the metric says. Tuning-to-the-number would have reverted it.

**"How do you know τ = 0.30 isn't overfitted?"**
A rule applied to a held-out half selects it independently, and the effect is +12.7% on dev
versus +12.2% on test.

**"Your headline metric is a cosine from the model that did the retrieval."**
Tested directly rather than argued about — see the circularity section.

**"What would you do next, with a month?"**
Train the chunk-level scheme classifier. Every hallucination observed is a state-scheme benefit
reported as a national entitlement, and in every case the qualifier *was present in the
retrieved context* and the generator dropped it. That makes it a generation-side failure that
retrieval improvements cannot reach, and a prompt rule is a request rather than a constraint.
Tagging chunks at ingestion and filtering at retrieval enforces structurally what the prompt
currently only asks for.
