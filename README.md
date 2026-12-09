# Ayushman Bharat AI — PM-JAY RAG System

> **Author:** Diganta Sen &nbsp;|&nbsp; **GitHub:** https://github.com/DigantaSen/Ayushman-Bharat-AI
>
> **Dataset:** [Google Drive Link](https://drive.google.com/drive/folders/142-w3AWPS5FhVqoC5l_BoH6uSpl9KSnu)
> **Demo Video:** [Google Drive Link](https://drive.google.com/file/d/1CuQl6hAgYufhl-tfxXz2A5KMpbVStwHt)

---

A **Retrieval-Augmented Generation** system that answers questions about India's PM-JAY health
scheme strictly from official National Health Authority documents.

> **[`ENGINEERING_LOG.md`](ENGINEERING_LOG.md)** records every defect found in this project's own
> measurements, what each one cost, and what fixing it measured — including the fixes that made a
> number *worse*. If you are evaluating this repository, start there.

Retrieval is hybrid: BM25 keyword search and dense vector search run in parallel, are merged by
Reciprocal Rank Fusion, re-scored by a cross-encoder, and compressed at sentence level before the
LLM sees anything. The full method, results and limitations are in **`report.pdf`**.

**Every number below is regenerable.** [How the numbers are produced](#how-the-numbers-are-produced)
documents each measurement and the exact command that reproduces it.

---

## Headline results

| Claim | Status |
|---|---|
| **+11.6% Context Relevance** over the prior dense pipeline (`t=4.36`, `p=0.000066`, n=50) | ✅ Holds under Bonferroni **and** expansion-matched control (+9.2%, `p=0.0016`) |
| ~~+7.0% Context Relevance over the semantic-only baseline~~ | ❌ **Withdrawn** — now +5.7% (`p=0.046`), above the corrected α=0.025. Nominal only |
| **Cross-encoder is load-bearing** — removing it costs 7.4% Context Relevance (`p=0.00056`) | ✅ Significant |
| **Zero hallucinations** in 45 questions, vs 3 for the semantic-only baseline | ✅ Observed, but **not** statistically significant (`p=0.25`) |
| **34/45 fully-grounded answers**, vs 28/45 baseline and 24/45 baseline+expansion | ✅ Observed, not significant |
| **Survives independent grading** — re-scored by LaBSE (+13.1%, `p=0.00100`) and MiniLM-L6 (+10.0%, `p=0.0022`), encoders that took no part in retrieval | ✅ The gain is not an artefact of grading the pipeline with its own encoder |
| **Effect size** *d* = 0.62 (medium), 95% CI `[+6.4%, +17.9%]` | ✅ Bootstrap over 50 paired queries |
| **Holds on held-out queries** — +12.2% (`p=0.0015`) on 25 queries that played no part in choosing τ | ⚠️ The effect holds, but the dev-only rule now selects τ = 0.40, **not** the adopted τ = 0.30 |
| **Alignment** (the second pre-specified metric) | ❌ **+4.4%, `p=0.063` — not significant** in any contrast against the prior pipeline |
| Keyword Recall vs the baseline | ↗️ **+15.7% (`p=0.042`)** — nominally significant after the re-ranking fix, up from +12.3% (`p=0.068`) |
| Context Precision / NDCG@4 | ⚠️ **Not** "no effect" — 95% CIs run to ±20–37%, so the benchmark is simply **underpowered** for them at n=50 |
| Context Precision / NDCG@4 **across runs** | ⚠️ Not comparable between benchmark runs at all — see [the shared-pool caveat](#a-caveat-on-context-precision-and-ndcg-across-runs) |
| ~~+24.6% Context Precision~~ | ❌ **Withdrawn** — artefact of a grading defect |
| ~~82.5% human-verified faithfulness~~ | ❌ **Withdrawn** — the harness never showed the annotator the context |

Two negative results worth knowing before you reuse any of this:

- **Query expansion is net harmful on its own** (−1.1pp vs the plain baseline). It drags queries
  toward the corpus's generic boilerplate. It survives in the full system only because BM25 searches
  the user's *original* wording in parallel.
- **Faithfulness rewards refusal.** An abstention can't be unfaithful, so a system that answers
  nothing scores 100%. Always read it alongside answer yield.

---

## Project structure

```
Ayushman-Bharat-AI/
├── src/                           # Application
│   ├── app.py                     # Streamlit frontend (chat, sidebar, theme, translation)
│   ├── rag_pipeline.py            # RAG backend: ingest, index, retrieve, compress, generate
│   └── styles_base.css / styles_light.css
│
├── evaluation/                    # Experiments — none of these are needed to run the app
│   ├── eval_metrics.py            # Retrieval benchmark — 14 configs x 50 queries, NO API calls
│   ├── significance_tests.py      # All metrics x all contrasts, + effect sizes and bootstrap CIs
│   ├── heldout_validation.py      # Selects tau/K on a dev half, reports on the held-out half
│   ├── independent_grading.py     # Re-scores saved contexts with encoders that did NOT retrieve
│   ├── check_consistency.py       # Asserts the write-ups quote what results/*.json actually says
│   ├── annotation_worksheet.py    # Blind human annotation worksheet + Cohen's kappa
│   ├── faithfulness_study.py      # Grounding study: generates 3 arms x 50 questions
│   ├── faithfulness_analyze.py    # Grounding study: statistics from answers + labels
│   └── faithfulness_check.py / faithfulness_baseline.py   # Interactive annotation harnesses
│
├── results/                       # Every number the write-up cites
│   ├── eval_results.json          # Output of eval_metrics.py (metrics + saved contexts)
│   ├── significance_tests.json    # Output of significance_tests.py
│   ├── heldout_validation.json    # Output of heldout_validation.py
│   ├── independent_grading.json   # Output of independent_grading.py
│   ├── faithfulness_study_raw.json    # Contexts + answers from the grounding study
│   ├── faithfulness_comparison.json   # Output of faithfulness_analyze.py
│   ├── faithfulness_labels.json   # LLM annotation labels — DATA, not code
│   ├── human_labels.json          # Author's blind annotation pass — DATA, not code
│   └── annotation_worksheet.md    # The worksheet that pass was made against
│
├── tests/test_pipeline.py         # 69 regression tests, one per defect ever found
├── project_paths.py               # Canonical paths, resolved from __file__ not the cwd
├── .github/workflows/tests.yml    # CI: regression suite on every push
│
├── README.md / ENGINEERING_LOG.md # What it is / every defect found and what it cost
├── report.pdf                     # Full write-up: method, results, defects, limitations
├── requirements.txt / packages.txt
│
├── data/                          # PM-JAY PDFs (not tracked — see Drive link above)
└── chroma_db/                     # Vector index (TRACKED — so clone-and-run works)
```

---

## Prerequisites

- Python **3.9+** (developed on 3.12), CPU only — no GPU needed
- PDFs in `./data/` (official NHA PM-JAY documents)
- An API key **only for generation and the grounding study**. The retrieval benchmark needs none.
  - Groq: https://console.groq.com
  - Google AI Studio: https://aistudio.google.com

---

## Setup

```bash
git clone https://github.com/DigantaSen/Ayushman-Bharat-AI
cd Ayushman-Bharat-AI

python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / Mac

pip install -r requirements.txt
```

The vector index is tracked, so **the app runs straight after install** — the PM-JAY PDFs are
needed only to rebuild it from scratch. To run:

Put your key in a `.env` file at the project root. It is read automatically, so it never has to be
pasted into the UI again:

```bash
cp .env.example .env
# then edit .env:   GROQ_API_KEY=gsk_...
```

`.env` is gitignored. A variable exported in your shell still takes precedence, which is what you
want for a one-off run against a different key:

```powershell
$env:GROQ_API_KEY = "gsk_..."   # Windows PowerShell
export GROQ_API_KEY="gsk_..."   # Linux / Mac
```

Then:

```bash
streamlit run src/app.py
```

On Streamlit Community Cloud, where no `.env` can be shipped, put the key in the app's **Secrets**
instead — the app reads `st.secrets` as a third source. If none of the three supplies a key, the
sidebar box appears as a fallback so a visitor can use their own.

First launch builds the vector index (a few minutes); subsequent launches load it from `chroma_db/`.

---

## How it works

```
PDFs ──► PyMuPDF extract ──► split 800/200 ──► quality filter ──► 1,155 chunks
                                                                    │
                                                    ┌───────────────┴───────────────┐
                                                    ▼                               ▼
                                          ChromaDB (all-mpnet-base-v2)        BM25Okapi
                                                    │                               │
Query ──► resolve ──► expand (LLM) ──► "Ayushman Bharat PM-JAY " + expanded ─►│      │
      └──────────────── original query, unexpanded ───────────────────────────┼──────┘
                                                    │                          │
                                                    └──────► RRF (k=60) ◄──────┘
                                                                 │
                                    cross-encoder re-rank (cap 12, micro-batch 4)
                                                                 │
                                      compress: keep sentences ≥ τ + scope qualifiers
                                                                 │
                                    type-aware prompt ──► LLM ──► citations + [NO_INFO]
```

### Why the sparse channel needs its own tokeniser

BM25 is in this pipeline to catch the acronym-dense terms (EHCP, SHA, TMS, NABH) a general-purpose
encoder never saw in training. It originally tokenised with `text.lower().split()`, which leaves
punctuation attached to the term. Policy prose names those acronyms mid-sentence, where they are
nearly always followed by a comma or full stop — so the terms BM25 existed to catch were exactly
the terms it was dropping:

```
document  "Under AB PM-JAY, the cover is Rs. 5 lakh."
query     "What is the PM-JAY cover in lakh?"

before    MATCHED: ['is', 'the', 'cover']          LOST: ['pm-jay', 'lakh', ...]
after     MATCHED: ['pm-jay','pm','jay','cover','lakh']    LOST: []
```

`bm25_tokenize()` is used by **both** the index and the query — normalising only one side removes the
term from the vocabulary they share, which is the shape of the original defect, and a regression test
pins that both call it. It applies four normalisations: punctuation-safe token boundaries that keep
internal hyphens; hyphenated tokens additionally emitting their parts (so a query written `PM JAY`
reaches a document written `PM-JAY`); thousands separators stripped inside numbers (a rate written
`1,052` matches `1052`); and stopword removal — which matters less for IDF, which already discounts
them, than for the document length BM25 divides by, since retaining them penalises exactly the long
clause-heavy sentences policy definitions are written in.

Two restrictions are deliberate, and tested. **Negations are kept** (`no`, `not`, `nor`): in a corpus
where exclusions are the answer to many questions, they are not noise. And **ALL-CAPS acronyms are
never plural-folded**, so `EHCPS` survives; folding is limited to `-ies→-y` and a trailing `-s`, with
`-ss/-us/-is/-as` protected so `process`, `status` and `analysis` are left alone.

**Measured effect, and its cost** (as measured at the time; the re-ranking fix below has since
moved these figures again). Context Relevance rose from +12.1% to **+13.0%** against the prior
pipeline and its *p*-value fell by more than an order of magnitude (`0.00013` → `0.000009`); Keyword
Recall against the baseline moved from +10.2% (`p=0.169`) to +12.3% (`p=0.068`), the right direction
but still not significant. **Alignment fell on all three contrasts** and lost significance twice:
`p=0.040` → `p=0.080` against the prior pipeline, and `p=0.011` → `p=0.032` against the baseline,
dropping out of Bonferroni. A plausible mechanism is that better lexical matching gives BM25 more
pull in the fusion, favouring chunks matching the query's *terms* over ones matching the ideal
answer's *meaning* — that is a hypothesis, untested. The change is kept on correctness grounds: a
sparse channel that drops `pm-jay` is not doing the job the architecture claims of it.

**Note the asymmetry.** The dense search uses the *expanded* query; BM25 uses the *original*.
That is deliberate and load-bearing — see [why expansion underperforms](#why-query-expansion-underperforms).

### Key components

| Stage | Choice | Why |
|---|---|---|
| Extraction | PyMuPDF | Preserves reading order better than layout-naive extractors |
| Chunking | 800 chars / 200 overlap | Generous overlap keeps a scope qualifier with the claim it qualifies |
| Quality filter | drops 195/1,350 chunks (14.4%) | Government PDFs flatten tables into digit soup that scores high lexically and is useless as evidence |
| Dense index | ChromaDB + `all-mpnet-base-v2` (768-d) | L2 search, threshold 0.80 |
| Sparse index | `BM25Okapi` | Robust on acronym-dense text (EHCP, SHA, TMS) an encoder never saw in training |
| Sparse tokeniser | shared by index and query | Punctuation-safe, hyphen-decomposing, stopworded. `.split()` kept punctuation attached, so `PM-JAY,` and `PM-JAY` were different terms — see below |
| Fusion | RRF, k=60 | BM25 scores and L2 distances aren't commensurable; RRF needs only rank order |
| Re-ranking | `ms-marco-MiniLM-L-6-v2` | Cap 12 candidates, micro-batch 4, `gc.collect()` between — bounds peak RAM |
| Compression | cosine ≥ τ + qualifier gate | 25.8% reduction while keeping scope qualifiers |
| Cache | cosine ≥ 0.95, 50 entries FIFO | Keyed on provider+model+language+flags so a Hindi request can't hit an English answer |

---

## How the numbers are produced

There are **two separate studies**. They answer different questions and have very different costs.

### Study 1 — Retrieval benchmark (free, deterministic)

**Question:** how good is the evidence assembled *before* the LLM sees it?

```bash
python evaluation/eval_metrics.py                     # ~25 min, CPU only, NO API KEY NEEDED
```

Runs **14 configurations × 50 ground-truth queries**, writes `eval_results.json`, prints
significance tests. It makes **zero API calls** — each query carries a hand-written static
expansion instead of calling the live expansion model, which keeps the benchmark deterministic and
runnable by anyone without credentials.

**The 5 metrics:**

| Metric | Definition | Measured on |
|---|---|---|
| Context Precision | fraction of returned chunks with graded relevance ≥ 1 | chunks |
| Keyword Recall | fraction of ground-truth keywords present in the context | context string |
| NDCG@4 | DCG of returned chunks ÷ DCG of the best 4 chunks **in the shared pool** | chunks |
| Context Relevance | `cos(query, context)` | context string |
| Context-Answer Alignment | `cos(ideal_answer, context)` | context string |

Because compression changes *sentences* and not *chunks*, **Context Precision and NDCG@4 cannot
move with τ** — they are constant down those columns by construction, not by accident.

**Relevance grading.** Each chunk is graded 0–3 by cosine similarity to the query's ideal answer,
binned by percentile. The percentiles are computed **once per query over the union of all
configurations' candidate pools**, so every configuration is graded against identical boundaries.
Grading each config against its own pool — which an earlier version did — gives a weak config's
best-of-a-bad-pool chunk the same grade 3 as a strong config's genuinely good chunk, normalising
away the exact difference being measured. An absolute similarity floor of 0.50 stops a uniformly
poor pool being graded on a curve.

#### A caveat on Context Precision and NDCG across runs

Shared-pool grading makes those two metrics comparable **within** a run and *not* comparable
**between** runs. The percentile boundaries are computed over the union of every configuration's
candidate pool, so changing what any one configuration retrieves moves the boundaries and regrades
configurations that did not change at all.

This is not hypothetical. The BM25 tokeniser fix above touches only the ten `Upgraded` configurations;
the four legacy ones never call BM25. Across the two runs those four returned **byte-identical
contexts** — Context Relevance, Alignment and Keyword Recall are unchanged on all 50 queries — yet
their NDCG@4 moved on 7 to 12 queries each, purely from the pool shifting underneath them.

It is the mirror image of the withdrawn +24.6% defect. There, per-configuration grading destroyed
comparability *within* a run; here, shared-pool grading destroys it *across* runs. Compare Context
Precision and NDCG only between configurations of the same run, never against a number from an
earlier one.

**Significance.** All comparisons are paired (same 50 queries) and tested with a paired *t*-test.
Two metrics are **pre-specified as confirmatory** — Context Relevance and Alignment — and judged
against a Bonferroni-corrected `α = 0.025`. Anything between 0.025 and 0.05 is reported as
*nominally significant only* and is not claimed. Every other metric and contrast is **exploratory**
with uncorrected *p*; a significant exploratory result is a hypothesis, not a finding.

```bash
python evaluation/significance_tests.py               # all 5 metrics x 4 contrasts, <1s, no re-run needed
```

It reads the per-query arrays `eval_metrics.py` already saved, so you can interrogate any contrast
without repeating the 25-minute benchmark.

> This split is why the withdrawn +24.6% claim was possible: a large-looking percentage on a noisy
> metric, quoted without a test. Context Precision improves 6.5% over the baseline — at `p=0.577`.

### Study 2 — Grounding study (costs API tokens + annotation)

**Question:** given that evidence, does the LLM actually stick to it?

```powershell
$env:GROQ_API_KEY = "gsk_..."
python evaluation/faithfulness_study.py --pace 20     # generates 3 arms x 50 questions
python evaluation/faithfulness_analyze.py             # statistics
```

**Three arms**, differing *only* in retrieval:

| Arm | Retrieval | Expansion |
|---|---|---|
| **A** Baseline | dense top-4 by L2 | none |
| **B** Baseline +exp | dense top-4 by L2 | live LLM |
| **C** Pipeline | BM25 + RRF + rerank + compress | live LLM |

**Symmetry contract** — held identical across arms so only retrieval varies: same questions in the
same order, same model at temperature 0, same `"Ayushman Bharat PM-JAY "` search prefix, same
3,500-char context cap, same `generate_answer()` call, same `[NO_INFO]` normalisation (so a refusal
can't even be *spelled* differently between arms).

> ⚠️ Omitting that search prefix from one arm invalidated an earlier version of this study. It
> changed **17 of 20** retrieved contexts, handicapped the baseline, and made the baseline appear to
> *beat* the pipeline. `faithfulness_study.py` now applies it uniformly.

**Annotation — who assigned these labels, and how they were checked.** The 135 shipped labels were
assigned by **an LLM (Claude Opus 5)** reading each answer against its own retrieved context;
`faithfulness_labels.json` records that in its `_annotator` field. The author then **independently
re-annotated a stratified sample of 40** — all 5 hallucinations, all 10 partials and a seeded draw of
25 fully-grounded items — **blind to the LLM labels**, using `annotation_worksheet.py`.

| Agreement, human vs LLM (n=40) | |
|---|---|
| Exact agreement | **33/40 = 82.5%** |
| Cohen's κ | **0.669** (substantial) |
| Disagreements involving a hallucination (N) | **1** |
| Faithfulness over the sample, human vs LLM labels | 0.763 vs 0.750 |

Six of the seven disagreements are `Y`↔`P` boundary calls that split three each way — the raters
differ on where "partially grounded" begins, not in strictness. **Four of the five hallucinations
were confirmed unanimously.** On the fifth, the human rater was *more lenient*: the answer adds a
State scheme's tiered cover to the PM-JAY figure, and the LLM called that a hallucination while the
human judged it partial, because the figures are present in the context rather than invented. That
direction is worth stating plainly — the obvious worry about an LLM grading another LLM is that it
will be soft, and here it was the stricter of the two.

This does not make the labels human-assigned: 95 of the 135 remain LLM-only. It establishes
something narrower — that on the subset carrying the argument, an independent reader broadly agreed,
and that the one substantive disagreement went against the machine's leniency, not for it. `faithfulness_check.py` and
`faithfulness_baseline.py` are interactive harnesses for a *human* pass; they were not used to
produce the shipped labels. This matters for how much weight the grounding study can carry: the
generator and the judge are both LLMs, so the labels are not an independent check, and every label
carries a written justification precisely so a reader can audit it. An independent human pass
remains outstanding and is listed as a limitation.

Every answer is read against **its own** retrieved context and labelled
`Y` (fully grounded) / `P` (partially grounded) / `N` (unsupported or misattributed claim), scored
1.0 / 0.5 / 0. Labels live in `faithfulness_labels.json` — **data, not code** — so a different
annotation pass (a human one, or a second annotator for inter-annotator agreement) can be scored by
the same analysis without editing anything.

**Resuming.** The study checkpoints after *every single arm-answer*:

```bash
python evaluation/faithfulness_study.py --resume      # skips completed, retries failures
python evaluation/faithfulness_study.py --limit 20    # first 20 questions only
python evaluation/faithfulness_study.py --arms A,C    # skip the expansion arm
```

> **Rate limits matter here.** A full run is ~250 calls ≈ **360,000 tokens**, against a Groq free
> tier of **200,000 tokens/day** — so a complete run spans two days. Worse, `generate_answer()`
> catches API errors and *returns them as answer text* rather than raising, so a naive harness
> records quota failures as if they were answers. `faithfulness_study.py` detects that sentinel
> explicitly and retries with backoff.

### Regression tests

```bash
python tests/test_pipeline.py                    # 69 assertions, seconds, no API key
```

One test per defect ever found: RRF prefix-collision de-duplication, cache partitioning, cache
bounding, compression qualifier behaviour, `debug_info["context"]` presence, prompt rules, and NDCG
pool normalisation.

---

## Results

### Grounding study (n=45, generator held constant)

| | A: Baseline | B: Baseline +exp | C: Pipeline |
|---|---|---|---|
| Grounded (Y) | 40 | 38 | **42** |
| Partial (P) | 2 | 5 | 3 |
| **Hallucinated (N)** | 3 | 2 | **0** |
| Abstentions | 12 | 14 | 8 |
| Substantive answers | 33 | 31 | **37** |
| **Faithfulness** | 91.1% | 90.0% | **96.7%** |
| Faithfulness (answered only) | 87.9% | 85.5% | **96.0%** |
| **Fully-grounded yield** | 28/45 | 24/45 | **34/45** |

| Contrast | Δ | Discordant | Sign *p* | Wilcoxon *p* | McNemar *p* |
|---|---|---|---|---|---|
| C vs A | +5.6pp | 8 (5–3) | 0.73 | 0.19 | 0.25 |
| C vs B | +6.7pp | 10 (7–3) | 0.34 | 0.13 | 0.50 |
| B vs A | −1.1pp | 12 (5–7) | 0.77 | 0.94 | 1.00 |

**Nothing is significant.** 37 of 45 items tie between C and A, and ties carry no information in a
paired test. Reaching significance at this effect size needs roughly **160–400 questions** — the
study is underpowered by about an order of magnitude, and no amount of annotating these 45 fixes it.

**28 of the 45 questions are held out** — they played no part in designing the prompt rules or the
compression gate that the pipeline benefits from.

### Why query expansion underperforms

Arm B is the clearest negative result here. Three measurements explain it:

1. **Boilerplate drift.** Every source document opens with the same generic blurb ("AB PM-JAY is a
   flagship health assurance scheme…"). Contexts containing it: **A 5/45, B 12/45, C 8/45.**
   Expansion more than doubles retrieval of text that answers nothing.
2. **The scheme name is added twice.** All **45/45** expansions contain "PM-JAY" or "Ayushman" — but
   the search string is *already* prefixed with it. Those tokens don't discriminate between chunks
   (every chunk is about PM-JAY); they just pull the query toward the corpus centroid, which *is*
   the boilerplate.
3. **Wording is diluted.** Only **70%** of a query's original content words survive expansion; 6/45
   lose more than half. `"How many days of pre-hospitalization are covered?"` →
   `"pre-hospitalization days coverage medical benefits Ayushman Bharat PM-JAY"`. That query
   abstained in arm B and answered correctly in A and C.

The full pipeline tolerates expansion because **BM25 searches the original query**, so the sparse
channel recovers terms the dense channel dilutes. Expansion isn't a retrieval improvement — it's a
recall-widening step that needs a lexical channel to catch what it drops.

### Failure taxonomy

Across 135 annotated answers, **every hallucination is the same class**: retrieved text applied to
the *wrong subject* when the context lacks the answer. None is invention from nothing.

All 5 baseline hallucinations are **scheme-scope errors** — a state or UT benefit reported as a
national entitlement, which would tell a beneficiary they're entitled to something they aren't:

- Rajasthan's MAA Yojana transplant packages reported as PM-JAY packages (×2)
- Andaman & Nicobar's ₹40,000 transport reimbursement reported as PM-JAY policy
- one state's tiered cover (₹2.5 lakh / ₹4 lakh) reported as the PM-JAY "Trust Model" rule
- MAA Yojana's ₹25 lakh limit imported as a PM-JAY figure

**In every case the qualifier was present in the retrieved context and the generator dropped it.**
That's not a retrieval failure — the evidence was supplied correctly and degraded at the last step.

---

## Hallucination defences — and their measured limits

| Defence | What it does | Measured effect |
|---|---|---|
| Hybrid retrieval + re-ranking | supplies better evidence | +11.6% Context Relevance (`p=0.000066`) |
| Context compression | drops low-relevance sentences, keeps scope qualifiers | 25.8% reduction |
| `[NO_INFO]` refusal | refuses when context is irrelevant | **34/39 = 87.2%** of inadequate-context cases |
| Prompt scope rules | requires state/UT attribution to be named | fixed some cases, missed others |
| ~~Post-generation filter~~ | strips "as an AI" style lines | **does no grounding check** — not a defence |

Two honest caveats. The `[NO_INFO]` refusal is the mechanism doing most of the work, and at 87.2% it
is useful but not dependable. And a prompt rule is a *request*, not a constraint — it moved
behaviour measurably without guaranteeing it. Enforcing scope structurally (tagging chunks with the
scheme they describe at ingestion, filtering at retrieval) would be stronger than instructing.

---

## App features

- 💬 Multi-turn chat with conversational memory
- 📄 Source citations naming document **and page**
- 🌐 English / Hindi toggle (`deep-translator`)
- 🌙 Dark / light theme
- 🔄 Runtime provider switching (Groq / Gemini)
- ⚡ Semantic response cache for repeat questions
- 💻 CPU-only, memory-bounded inference — no GPU required

---

### A note on the tracked vector index

`chroma_db/` is committed so that `git clone && streamlit run src/app.py` works without the 186 MB
of source PDFs, and so Streamlit Community Cloud — which builds from the repository alone — can
deploy the app at all.

One consequence is worth knowing before it confuses you. **SQLite rewrites internal pages when the
store is merely opened**, so simply running the app leaves `chroma_db/chroma.sqlite3` showing as
modified even though no document changed. Committing that churn would add ~10 MB to history every
time. To suppress it locally:

```bash
git update-index --skip-worktree chroma_db/chroma.sqlite3     # ignore local churn
git update-index --no-skip-worktree chroma_db/chroma.sqlite3  # undo, e.g. to commit a real rebuild
```

This is a per-clone setting, not a repository one, so it has to be applied once on each machine.
Reverse it deliberately whenever you rebuild the index from `data/` and genuinely want the new
index committed.

## Troubleshooting

| Problem | Fix |
|---|---|
| "No GROQ_API_KEY found" | Create `.env` from `.env.example`, export the variable, or paste it in the sidebar |
| Model-not-found (404) | Hosted models get decommissioned. `PROVIDERS` in `rag_pipeline.py` currently targets `openai/gpt-oss-120b` and `gemini-2.5-flash` |
| Rate limit (429) | Free tier is 200k tokens/day. Use `--pace` and `--resume` on the study scripts |
| Index looks stale | Delete `chroma_db/` and restart; it rebuilds from `data/` |
| Out of memory | Lower `_MAX_RERANK_CANDIDATES` / `_MAX_RERANK_BATCH` in `rag_pipeline.py` |

---

## System requirements

CPU only. ~2 GB RAM for the embedding and cross-encoder models, ~500 MB disk for the index and
cached weights. First run downloads `all-mpnet-base-v2` and `ms-marco-MiniLM-L-6-v2` from
HuggingFace.
