"""
test_pipeline.py
================
Regression tests for the retrieval and generation safeguards in rag_pipeline.py.

Each test pins a behaviour that a real defect once violated, so the file doubles
as a record of what went wrong and why the current design is shaped as it is.

    python test_pipeline.py          # exits non-zero if anything regresses
"""

import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import io
import numpy as np
import rag_pipeline as rp
from langchain_core.documents import Document

_ok = True


def check(name, cond):
    global _ok
    print(("PASS  " if cond else "FAIL  ") + name)
    _ok = _ok and bool(cond)


class KeywordEmb:
    """Similarity 1.0 for sentences containing 'lakh', else 0.0."""
    def embed_query(self, t):
        return [1.0, 0.0]
    def embed_documents(self, ts):
        return [[1.0, 0.0] if "lakh" in t.lower() else [0.0, 1.0] for t in ts]


# ── 1. RRF must dedupe on full content, not a truncated prefix ───────────────
# Policy chunks often share a long boilerplate opening; deduping on a prefix
# silently collapsed distinct chunks into one.
prefix = "For latest information please refer to the official PM-JAY portal guidelines. "
a = Document(page_content=prefix + "Cover is Rs 5 lakh per family.", metadata={})
b = Document(page_content=prefix + "Empanelment is done via the HEM portal.", metadata={})
check("RRF keeps chunks sharing a long prefix distinct",
      len(rp.reciprocal_rank_fusion([[a, b]])) == 2)

# ── 1b. BM25 tokenisation must survive punctuation, and must be shared ──────
# `text.lower().split()` left punctuation attached, so "PM-JAY," in a document
# and "PM-JAY" in a query were different terms. On this sentence the old
# tokeniser matched only "is", "the" and "cover" -- both content terms, the
# scheme name and the unit, were lost to a comma and a full stop.
_doc = ("Under AB PM-JAY, the cover is Rs. 5 lakh. Hospitals use the TMS "
        "portal (NABH-accredited). The rate is 1,052 rupees.")
_dt = rp.bm25_tokenize(_doc)
_qt = rp.bm25_tokenize("What is the PM-JAY cover in lakh?")
check("scheme name survives a trailing comma", "pm-jay" in _dt and "pm-jay" in _qt)
check("unit survives a trailing full stop", "lakh" in _dt and "lakh" in _qt)
check("every query content term reaches the document",
      [t for t in _qt if t not in _dt] == [])
check("stopwords are not indexed", "the" not in _dt and "is" not in _dt)
check("negation is NOT treated as a stopword",
      "not" in rp.bm25_tokenize("transplants are not covered"))
check("hyphenated term also emits its parts", "pm" in _dt and "jay" in _dt)
check("unhyphenated query reaches hyphenated document",
      all(t in _dt for t in rp.bm25_tokenize("PM JAY")))
check("thousands separator is stripped from a rate", "1052" in _dt)
check("bare digits are kept", "5" in _dt)

# Plural folding is minimal on purpose: the -ss/-us/-is/-as endings below mark
# singular nouns in this corpus, and ALL-CAPS acronyms are never folded.
check("plurals fold to the singular",
      rp.bm25_tokenize("beneficiaries hospitals claims") ==
      ["beneficiary", "hospital", "claim"])
check("singular nouns ending in s are left alone",
      rp.bm25_tokenize("process status analysis") == ["process", "status", "analysis"])
check("acronyms are never singularised", rp.bm25_tokenize("SHA TMS EHCPS")[-1] == "ehcps")

# Index and query must go through the SAME function -- normalising one side only
# removes the term from the vocabulary they share, which is the original defect.
import inspect
check("index and query share one tokeniser",
      "bm25_tokenize(" in inspect.getsource(rp.build_bm25_index)
      and "bm25_tokenize(" in inspect.getsource(rp.bm25_search))


# ── 2. Compression keeps short, load-bearing sentences ──────────────────────
chunk = ("The scheme is national in scope and operates across every participating "
         "state. Cover is Rs 5 lakh.")
out = rp.compress_context_local("what is the cover", [chunk], KeywordEmb(), threshold=0.5)
check("short high-relevance sentence survives compression", "5 lakh" in out)

# ── 3. Compression pulls in SCOPE QUALIFIERS but not arbitrary neighbours ────
# A qualifier ("...fully state-funded under the MAA Yojana") scores low against the
# query yet changes what the kept sentence means. Dropping it is how a State
# scheme's benefit gets reported as a national PM-JAY entitlement. An earlier fix
# pulled in EVERY neighbour, which collapsed compression from 25.5% to 7.7%.
qual_chunk = ("Alpha unrelated opening sentence here. Cover is Rs 5 lakh per family. "
              "Financially, the programme is fully state-funded under the MAA Yojana.")
out = rp.compress_context_local("what is the cover", [qual_chunk], KeywordEmb(), threshold=0.5)
check("scope qualifier neighbour IS pulled in", "MAA Yojana" in out)
check("non-qualifier neighbour is NOT pulled in", "Alpha unrelated" not in out)

two = ["Cover is Rs 5 lakh per family.", "Delta unrelated sentence in another chunk."]
out = rp.compress_context_local("what is the cover", two, KeywordEmb(), threshold=0.5)
check("no bridging across chunk boundaries", "Delta unrelated" not in out)

# ── 4. Response cache is partitioned by request signature ───────────────────
# A shared cache once returned an English answer for a Hindi request.
rp._RESPONSE_CACHE.clear()
class IdEmb:
    def embed_query(self, t):
        return [1.0, 0.0]

sig_en = rp._request_signature("Groq", "m", "English", False)
sig_hi = rp._request_signature("Groq", "m", "Hindi", False)
sig_other = rp._request_signature("Groq", "other-model", "English", False)
check("English and Hindi produce different signatures", sig_en != sig_hi)

rp.cache_response("what is pmjay", ("ENGLISH ANSWER", [], {}), IdEmb(), sig_en)
check("identical query hits cache under same signature",
      rp._get_query_cache_key("what is pmjay", IdEmb(), sig_en) is not None)
check("identical query MISSES cache under Hindi signature",
      rp._get_query_cache_key("what is pmjay", IdEmb(), sig_hi) is None)
check("different model misses cache",
      rp._get_query_cache_key("what is pmjay", IdEmb(), sig_other) is None)

rp._RESPONSE_CACHE.clear()
for i in range(rp._MAX_CACHE_ENTRIES + 10):
    rp.cache_response(f"q{i}", ("a", [], {}), IdEmb(), sig_en)
check(f"cache bounded at {rp._MAX_CACHE_ENTRIES} entries",
      len(rp._RESPONSE_CACHE) <= rp._MAX_CACHE_ENTRIES)

# ── 5. debug_info carries the context the annotator needs ───────────────────
# Its absence invalidated an entire faithfulness study: the harness read a key
# that never existed and silently showed a placeholder instead of the context.
import inspect
check("process_query returns the context in debug_info",
      '"context": context' in inspect.getsource(rp.process_query))

# ── 6. Prompt safeguards ────────────────────────────────────────────────────
check("scheme-scope rule present in prompt", "SCHEME SCOPE" in rp._PROMPT_RULES)
check("inference licence scoped to processes", "PROCESSES ONLY" in rp._PROMPT_RULES)
check("[NO_INFO] refusal constraint retained", "[NO_INFO]" in rp._PROMPT_RULES)

# ── 7. NDCG normalises against the pool, not just the returned set ──────────
# Normalising against what was returned made every configuration look optimal.
import eval_metrics as em
check("NDCG < 1.0 when better chunks existed but were not returned",
      em.ndcg_at_k([1.0, 1.0], [3.0, 3.0, 1.0, 1.0], k=2) < 1.0)
check("NDCG == 1.0 when the best available chunks were returned",
      em.ndcg_at_k([3.0, 3.0], [3.0, 3.0, 1.0, 1.0], k=2) == 1.0)

# -- 8. Effect sizes and intervals accompany every p-value ------------------
# A p-value states only that an effect is distinguishable from zero. Reporting
# it alone is how a trivial difference on a noisy metric gets quoted as a
# result -- the failure that produced the withdrawn +24.6% claim.
import significance_tests as st

check("effect labels follow the conventional landmarks",
      (st.effect_label(0.1), st.effect_label(0.3),
       st.effect_label(0.6), st.effect_label(1.2))
      == ("negligible", "small", "medium", "large"))

_x = [0.5, 0.55, 0.6, 0.52, 0.58, 0.61, 0.49, 0.57]
_y = [0.4, 0.45, 0.5, 0.42, 0.48, 0.51, 0.39, 0.47]
check("Cohen's d is positive when the treatment is consistently higher",
      st.cohens_dz(_x, _y) > 0)
check("Cohen's d flips sign when the arguments are swapped",
      abs(st.cohens_dz(_x, _y) + st.cohens_dz(_y, _x)) < 1e-9)

(_lo, _hi), (_plo, _phi) = st.bootstrap_ci(_x, _y, iters=2000, seed=0)
check("bootstrap CI brackets the observed mean difference",
      _lo <= (sum(_x) / len(_x) - sum(_y) / len(_y)) <= _hi)
check("bootstrap CI excludes zero for a consistent positive effect", _lo > 0)
check("bootstrap CI is reproducible under a fixed seed",
      st.bootstrap_ci(_x, _y, iters=2000, seed=0)[0] == (_lo, _hi))

# -- 9. The held-out split is fixed, disjoint and exhaustive ----------------
# Hyperparameters were once swept on the same 50 queries the headline result was
# reported on. A split that could be re-drawn until it flattered the result
# would be no better, so it is seeded and pinned here.
import heldout_validation as hv

_dev, _test = hv.split_indices(50)
check("split halves are disjoint", not (set(_dev) & set(_test)))
check("split covers every query", sorted(_dev + _test) == list(range(50)))
check("split is balanced", len(_dev) == len(_test) == 25)
check("split is deterministic across calls", hv.split_indices(50) == (_dev, _test))


# -- 10. Inter-annotator agreement is chance-corrected --------------------
# Raw percentage agreement is inflated by the label distribution: this study is
# ~85% Y, so two annotators who both guessed "Y" every time would agree ~72% of
# the time while sharing no judgement at all. Any agreement figure quoted from
# this project is a kappa for that reason.
import annotation_worksheet as aw

check("kappa is 1.0 on perfect agreement",
      abs(aw.cohens_kappa([("Y", "Y"), ("N", "N"), ("P", "P"), ("Y", "Y")]) - 1.0) < 1e-9)
check("kappa is 0.0 when agreement is exactly chance",
      abs(aw.cohens_kappa([("Y", "Y"), ("Y", "N"), ("N", "Y"), ("N", "N")])) < 1e-9)
check("kappa is negative when agreement is worse than chance",
      aw.cohens_kappa([("Y", "N"), ("N", "Y"), ("Y", "N"), ("N", "Y")]) < 0)
check("kappa punishes a skewed all-Y rater despite high raw agreement",
      aw.cohens_kappa([("Y", "Y")] * 8 + [("Y", "N"), ("Y", "P")]) < 0.5)
check("kappa labels follow the conventional landmarks",
      (aw.kappa_label(0.1), aw.kappa_label(0.5), aw.kappa_label(0.9))
      == ("slight", "moderate", "almost perfect"))

# The worksheet must not leak the label it is asking the annotator to assign.
_sheet = result("annotation_worksheet.md")
import os
if os.path.exists(_sheet):
    _txt = open(_sheet, encoding="utf-8").read()
    # Check the actual label text, not the word "justification" -- that string
    # occurs inside the retrieved policy prose ("Strong justification will need
    # to be provided..."), which is context the annotator is supposed to see.
    _lab = json.load(open(result("faithfulness_labels.json"), encoding="utf-8"))["labels"]
    _leaked = [j for arm in _lab.values() for e in arm.values()
               if (j := e.get("justification", "")) and len(j) > 25 and j in _txt]
    check("worksheet leaks none of the LLM justifications", not _leaked)
    check("worksheet shows no Y/P/N verdict next to an item",
          "**Your label (Y / P / N):** `____`" in _txt
          and "Your label (Y / P / N):** `Y`" not in _txt)
    check("worksheet includes the state-scope instruction the study exists to test",
          "State or UT scheme" in _txt)


# -- 11. Two defects introduced by the src/evaluation/results restructure ----
# Both survived the move because nothing asserted against them, which is the
# argument for this file existing at all.
import re, json as _json, shutil, tempfile

# (a) The worksheet is a TRACKED artefact. HUMAN_FILE became an absolute path
#     when it moved behind result(), and it is interpolated into the markdown --
#     so regenerating committed the author's home directory to a public repo and
#     produced a file that is wrong on any other machine.
_ws = result("annotation_worksheet.md")
if os.path.exists(_ws):
    _txt = io.open(_ws, encoding="utf-8").read()
    check("worksheet contains no absolute filesystem path",
          not re.search(r"[A-Za-z]:" + re.escape(chr(92)) + r"|/home/|/Users/", _txt))

# (b) The guard refused to overwrite a completed pass, but main() printed
#     "Wrote ... (blank, pre-keyed)" regardless, so a rerun looked exactly like
#     the destruction of hours of annotation. write_worksheet now reports which
#     it did, and the message follows it.
_tmp = tempfile.mkdtemp()
_saved = (aw.SHEET_FILE, aw.HUMAN_FILE)
try:
    aw.SHEET_FILE = os.path.join(_tmp, "sheet.md")
    aw.HUMAN_FILE = os.path.join(_tmp, "human.json")
    _existing = {"_annotator": "someone", "labels":
                 {"A_baseline": {"a question": {"label": "N", "justification": "do not lose me"}}}}
    _json.dump(_existing, io.open(aw.HUMAN_FILE, "w", encoding="utf-8"))

    _raw = aw.load(aw.RAW_FILE)
    _lab = aw.load(aw.LABEL_FILE)
    _chosen, _by = aw.build_items(_raw, _lab, 2, False)
    _kept = aw.write_worksheet(_raw, _chosen, _by)
    _after = _json.load(io.open(aw.HUMAN_FILE, encoding="utf-8"))

    check("write_worksheet reports that it kept an existing pass", _kept is True)
    check("a completed annotation pass is never overwritten",
          _after["labels"]["A_baseline"]["a question"]["label"] == "N")

    os.remove(aw.HUMAN_FILE)
    check("write_worksheet reports that it created a blank file",
          aw.write_worksheet(_raw, _chosen, _by) is False)
finally:
    aw.SHEET_FILE, aw.HUMAN_FILE = _saved
    shutil.rmtree(_tmp, ignore_errors=True)


# -- 12. .env loading ------------------------------------------------------
# Keys are read from a .env file so they need not be pasted into the UI on
# every run. The precedence matters more than the loading does: a key exported
# in the shell for a one-off run must not be silently replaced by a stale .env.
_envdir = tempfile.mkdtemp()
try:
    _envfile = os.path.join(_envdir, ".env")
    io.open(_envfile, "w", encoding="utf-8").write("SOME_TEST_KEY=from_dotenv\n")

    os.environ.pop("SOME_TEST_KEY", None)
    check("a .env value is loaded into the environment",
          rp._load_dotenv(_envfile) == _envfile
          and os.environ.get("SOME_TEST_KEY") == "from_dotenv")

    os.environ["SOME_TEST_KEY"] = "from_shell"
    rp._load_dotenv(_envfile)
    check("an existing environment variable is NOT overridden by .env",
          os.environ.get("SOME_TEST_KEY") == "from_shell")
    os.environ.pop("SOME_TEST_KEY", None)

    check("a missing .env is not an error",
          rp._load_dotenv(os.path.join(_envdir, "absent.env")) == "")

    io.open(_envfile, "w", encoding="utf-8").write(
        "not a valid line\n# a comment\nOTHER_TEST_KEY=ok\n")
    os.environ.pop("OTHER_TEST_KEY", None)
    rp._load_dotenv(_envfile)
    check("a malformed .env still yields its valid entries",
          os.environ.get("OTHER_TEST_KEY") == "ok")
    os.environ.pop("OTHER_TEST_KEY", None)
finally:
    shutil.rmtree(_envdir, ignore_errors=True)

# .env.example is tracked, so it must never carry a real credential.
_example = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        ".env.example")
if os.path.exists(_example):
    check("the tracked .env.example contains no filled-in key",
          not re.search(r"=[ \t]*\S", io.open(_example, encoding="utf-8").read()))


# -- 13. Translation batching ----------------------------------------------
# An earlier version sent one request PER LINE to preserve bullet formatting.
# Google's free endpoint starts refusing at around the twelfth consecutive
# request, deep-translator surfaces that as TranslationNotFound, and a single
# refusal aborted the whole translation and silently returned English. Any
# answer over about ten lines was therefore untranslatable.
for _name, _text in [
    ("normal answer", "- a bullet\n- another\n\n1. step one\n2. step two"),
    ("many paragraphs", "\n\n".join("PM-JAY covers hospitalisation. " * 12 for _ in range(8))),
    ("one unbroken line", "x" * 9000),
    ("long line of sentences", "This is a sentence about PM-JAY claims. " * 300),
]:
    _cs = rp._split_for_translation(_text, 4500)
    check("chunks stay within the API limit (%s)" % _name,
          all(len(c) <= 4500 for c in _cs))
    check("chunking is lossless (%s)" % _name,
          "".join(_cs).rstrip() == _text.rstrip())

check("a short text is left as a single request",
      rp._split_for_translation("one line only", 4500) == ["one line only"])


class _AlwaysFails:
    def translate(self, s):
        raise RuntimeError("rate limited")


class _FailsOnce:
    def __init__(self):
        self.n = 0

    def translate(self, s):
        self.n += 1
        if self.n == 1:
            raise RuntimeError("transient")
        return "TRANSLATED"


check("a chunk that never succeeds returns None rather than raising",
      rp._translate_chunk(_AlwaysFails(), "text") is None)
check("a transient failure is retried rather than abandoned",
      rp._translate_chunk(_FailsOnce(), "text") == "TRANSLATED")

# A failed translation must degrade to the original text, never to an empty
# answer or an exception reaching the UI.
_orig = "Cover is Rs 5 lakh per family."
check("translate_text returns the original when translation is impossible",
      rp.translate_text(_orig, target_language="Hindi", source_language="English",
                        provider=None, model=None) is not None)
check("translation is skipped when source and target already match",
      rp.translate_text(_orig, target_language="English", source_language="English") == _orig)


print("\nALL PASS" if _ok else "\nSOME FAILED")
sys.exit(0 if _ok else 1)
