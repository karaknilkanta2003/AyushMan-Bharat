import os
import glob
import gc
import logging
import warnings

# ── Silence HuggingFace / transformers noise (env vars + logging API) ─────────
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
warnings.filterwarnings("ignore")
for _logger_name in ("transformers", "sentence_transformers",
                      "langchain", "langchain_core", "chromadb"):
    logging.getLogger(_logger_name).setLevel(logging.ERROR)
# ─────────────────────────────────────────────────────────────────────────────

# ── Console encoding ─────────────────────────────────────────────────────────
# On Windows sys.stdout defaults to cp1252, which cannot represent characters
# this pipeline handles constantly: the non-breaking hyphen the generator emits
# in "pre-hospitalization", rupee signs, Devanagari from the translator.
#
# This is not cosmetic. Roughly forty diagnostic prints here interpolate model
# or corpus text, and several sit inside try blocks -- so a character the
# console cannot encode raises UnicodeEncodeError, the except swallows it, and
# the feature silently degrades. Observed: generate_multiple_queries returned a
# variant containing U+2011, printing it raised, the handler caught it, and
# multi-query quietly fell back to a single query while reporting nothing worse
# than "[MultiQuery ERROR]".
import sys as _sys
for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass          # not a real console (pytest capture, a pipe): nothing to fix

import chromadb
import fitz  # pymupdf — better PDF extraction
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from sentence_transformers import CrossEncoder
import re as _re
import numpy as np
from rank_bm25 import BM25Okapi

# ---------------------------------------------------------------------------
# .env loading
# ---------------------------------------------------------------------------
# Loaded here rather than in app.py so that every entry point benefits: the app,
# faithfulness_study.py, and the interactive annotation harnesses all need a
# provider key, and all of them import this module.
#
# python-dotenv does the parsing. It is not a new dependency -- pydantic-settings
# requires it and langchain requires that -- but it is pinned explicitly in
# requirements.txt anyway, because relying on a transitive dependency that
# nothing declares is how an install breaks silently later.
#
# override=False means an environment variable already set in the shell wins.
# That is dotenv's own default and the one that avoids surprises: a key exported
# for a single run is not silently replaced by a stale .env.
def _load_dotenv(path: str = None) -> str:
    """Populate os.environ from the repository's .env. Returns the path used, or ''."""
    path = path or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if not os.path.isfile(path):
        return ""
    try:
        from dotenv import load_dotenv
        load_dotenv(path, override=False)
        return path
    except Exception as e:          # a missing or malformed .env must never be fatal
        print(f"[dotenv] Could not load {path}: {e}", flush=True)
        return ""


_DOTENV_PATH = _load_dotenv()


# ---------------------------------------------------------------------------
# Provider config — free tiers only
# ---------------------------------------------------------------------------
PROVIDERS = {
    "Groq (GPT-OSS — Free)": {
        "env_key": "GROQ_API_KEY",
        # Groq decommissioned the Llama-3.x chat models; these are the current
        # general-purpose chat models the free tier serves.
        "models": [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
        ],
        "default_model": "openai/gpt-oss-120b",
    },
    "Gemini (Google AI Studio — Free)": {
        "env_key": "GOOGLE_API_KEY",
        # gemini-1.5-flash was retired; these are the current Flash models.
        "models": [
            "gemini-2.5-flash",
            "gemini-2.0-flash",
        ],
        "default_model": "gemini-2.5-flash",
    },
}


def get_llm(provider: str = None, model: str = None):
    """Return the correct LangChain LLM object for the chosen provider."""
    _default_key = next(iter(PROVIDERS))
    cfg = PROVIDERS.get(provider, PROVIDERS[_default_key])
    chosen_model = model or cfg["default_model"]
    api_key = os.environ.get(cfg["env_key"], "")

    # Fail fast with a clear error when API key is missing
    if not api_key:
        raise ValueError(
            f"Missing API key for provider '{provider or _default_key}'. "
            f"Set environment variable '{cfg['env_key']}' or provide the key in the app sidebar."
        )

    if provider and provider.startswith("Gemini"):
        return ChatGoogleGenerativeAI(
            model=chosen_model,
            google_api_key=api_key,
            temperature=0,
            max_output_tokens=2048,
        )
    else:
        return ChatGroq(
            model=chosen_model,
            api_key=api_key,
            temperature=0,
            max_tokens=2048,
        )


# GoogleTranslator's documented limit is 5000 characters per request; leave room
# so that a chunk boundary never lands mid-way through the limit.
_TRANSLATE_CHUNK_CHARS = 4500
_TRANSLATE_RETRIES = 3


def _split_for_translation(text: str, limit: int) -> list:
    """Split text into request-sized pieces, preferring paragraph then line breaks.

    Separators are kept with the preceding piece so that reassembly is a plain
    join: bullet lists, numbering and blank lines survive unchanged.
    """
    if len(text) <= limit:
        return [text]
    chunks, current = [], ""
    for para in text.split("\n\n"):
        block = para + "\n\n"
        if len(current) + len(block) <= limit:
            current += block
            continue
        if current:
            chunks.append(current)
            current = ""
        if len(block) <= limit:
            current = block
            continue
        # A single paragraph over the limit: fall back to line granularity, and
        # then to sentence and finally to raw character boundaries. A line with
        # no break in it at all would otherwise be emitted oversized and be
        # rejected by the API -- the failure this splitter exists to prevent.
        for line in block.split("\n"):
            for piece in _split_oversized(line + "\n", limit):
                if len(current) + len(piece) > limit and current:
                    chunks.append(current)
                    current = ""
                current += piece
    if current:
        chunks.append(current)
    return chunks


def _split_oversized(piece: str, limit: int) -> list:
    """Break a single over-long line on sentence ends, then on hard boundaries."""
    if len(piece) <= limit:
        return [piece]
    out, current = [], ""
    for sentence in _re.split(r"(?<=[.!?])\s+", piece):
        sentence = sentence + " "
        if len(current) + len(sentence) > limit and current:
            out.append(current)
            current = ""
        if len(sentence) > limit:                 # no sentence break either
            for i in range(0, len(sentence), limit):
                out.append(sentence[i:i + limit])
            continue
        current += sentence
    if current:
        out.append(current)
    return out


def _translate_chunk(translator, chunk: str):
    """Translate one chunk, retrying on the transient failures. None if it never succeeds.

    Google's free endpoint rate-limits, and deep-translator surfaces that as
    TranslationNotFound rather than as an HTTP error, so it is indistinguishable
    from a genuine miss and has to be retried rather than trusted.
    """
    import time as _time
    for attempt in range(_TRANSLATE_RETRIES):
        try:
            out = translator.translate(chunk.strip())
            if out:
                # Restore whatever leading/trailing whitespace the chunk carried,
                # so joining the chunks reproduces the original line structure.
                lead = chunk[:len(chunk) - len(chunk.lstrip())]
                tail = chunk[len(chunk.rstrip()):]
                return lead + out + tail
        except Exception:
            pass
        if attempt < _TRANSLATE_RETRIES - 1:
            _time.sleep(0.6 * (attempt + 1))       # brief backoff, then try again
    return None


def translate_text(text: str, target_language: str, provider: str = None,
                   model: str = None, source_language: str = None) -> str:
    """Translate a response using Google Translate (no token limits, always complete).

    Uses deep-translator, which calls Google Translate under the hood.

    Sends the whole answer in as few requests as the 5000-character limit
    allows. An earlier version translated one *line* per request to preserve
    bullet formatting, which meant a ten-line answer made ten calls; Google's
    free endpoint starts refusing at around the twelfth consecutive request, and
    a single refusal aborted the entire translation and silently returned the
    English text. Google preserves line breaks, bullets and numbering within one
    request, so the formatting that splitting was meant to protect survives
    anyway.

    A chunk that still fails after retries keeps its original text rather than
    discarding the whole translation.
    """
    if not text.strip():
        return text
    nt = (target_language or "English").strip().lower()
    ns = (source_language or "").strip().lower()
    # No translation needed if already in target language
    if nt.startswith("en") and ns.startswith("en"):
        return text
    if nt.startswith("hi") and ns.startswith("hi"):
        return text

    src_code = "hi" if ns.startswith("hi") else "en"
    tgt_code = "hi" if nt.startswith("hi") else "en"

    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source=src_code, target=tgt_code)
        chunks = _split_for_translation(text, _TRANSLATE_CHUNK_CHARS)
        out, failed = [], 0
        for chunk in chunks:
            if not chunk.strip():
                out.append(chunk)                 # blank line: nothing to translate
                continue
            done = _translate_chunk(translator, chunk)
            if done is None:
                out.append(chunk)                 # keep the original, do not abandon the rest
                failed += 1
            else:
                out.append(done)
        result = "".join(out).strip()
        note = f", {failed}/{len(chunks)} chunk(s) untranslated" if failed else ""
        print(f"[Translation] {src_code}->{tgt_code}: {len(text)} -> {len(result)} chars "
              f"in {len(chunks)} request(s){note}", flush=True)
        return result or text
    except Exception as e:
        # ASCII-safe: the message can contain the source text, and a Windows
        # cp1252 console raises UnicodeEncodeError while printing it -- which
        # turned a recoverable translation failure into a crash.
        print("\n[Translation ERROR] " + repr(e)[:300], flush=True)
        return text


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# The repository root, one level above src/. data/ and chroma_db/ are siblings
# of src/, not children of it.
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(_BASE_DIR, "data")
CHROMA_PATH = os.path.join(_BASE_DIR, "chroma_db")
_COLLECTION_NAME = "pmjay_mpnet"   # new name: signals mpnet embeddings

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
_EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"
_RERANKER_MODEL  = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker: CrossEncoder = None      # lazy-loaded
_bm25_index: "BM25Okapi | None" = None
_bm25_docs: list = []              # mirrors ChromaDB chunks for BM25
_embeddings_model = None            # shared singleton (set in create_vector_store)
# (signature, resolved_query) -> (answer, sources, debug_info, q_emb, signature)
_RESPONSE_CACHE: dict = {}

# Memory-management constants
_MAX_RERANK_CANDIDATES = 12   # hard cap on docs fed to the cross-encoder
_MAX_RERANK_BATCH     = 4    # pairs processed per forward-pass to limit peak RAM
_MAX_CACHE_ENTRIES    = 50   # evict oldest entries beyond this limit


def get_embeddings():
    """768-dim mpnet embeddings — higher quality than MiniLM (CPU-only, no CUDA)."""
    return HuggingFaceEmbeddings(
        model_name=_EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True, "batch_size": 8},  # small batch → lower peak RAM
    )


def get_reranker() -> CrossEncoder:
    """Lazy-load the cross-encoder reranker (loaded once per session)."""
    global _reranker
    if _reranker is None:
        print("[Reranker] Loading cross-encoder...", flush=True)
        _reranker = CrossEncoder(_RERANKER_MODEL)
        print("[Reranker] Ready.", flush=True)
    return _reranker


# Every chunk in this corpus is about PM-JAY, so the scheme's own name carries
# no information that distinguishes one chunk from another. The report already
# makes this argument about query expansion -- "those tokens don't discriminate
# between chunks; they just pull the query toward the corpus centroid, which IS
# the boilerplate" -- and the cross-encoder turns out to be susceptible to
# exactly the same thing.
#
# Observed on "How can I apply for the PM-JAY (Ayushman Bharat) scheme?": the
# four chunks the re-ranker promoted were all generic scheme description
# saturated with the scheme's name, while the chunk headed "Enrolment Process",
# which actually answers the question, was ranked sixth and discarded. The
# generator then correctly returned [NO_INFO], because the evidence it was
# handed genuinely did not contain an answer.
_SCHEME_NAME = _re.compile(
    r"\b(ab\s+pm[-\s]?jay|pm[-\s]?jay|pmjay|pradhan mantri jan arogya yojana"
    r"|ayushman bharat|ayushman)\b", _re.I)
_RERANK_STOPWORDS = {
    "how", "can", "i", "do", "does", "what", "is", "are", "the", "a", "an",
    "for", "of", "in", "to", "under", "which", "who", "when", "where", "and", "or"}


def rerank_query(query: str, min_content_words: int = 2) -> str:
    """Strip the scheme name from a query before cross-encoder scoring.

    Falls back to the original whenever too little would survive: "What is
    PM-JAY?" must not become "What is". The guard is what makes this safe to
    apply unconditionally rather than only to long queries.
    """
    out = _SCHEME_NAME.sub(" ", query)
    out = _re.sub(r"\(\s*\)|\[\s*\]", " ", out)        # brackets emptied by the strip
    out = _re.sub(r"\s+([,.;:?!])", r"\1", out)
    out = _re.sub(r"\s{2,}", " ", out).strip(" ?,.:;-()")
    content = [w for w in _re.findall(r"[a-z0-9]+", out.lower())
               if w not in _RERANK_STOPWORDS]
    return out if len(content) >= min_content_words else query


def rerank_docs(query: str, docs: list, top_k: int = 4) -> list:
    """Re-rank candidates by cross-encoder relevance; return top_k.

    Memory-safe: caps input at _MAX_RERANK_CANDIDATES and processes pairs
    in small batches (_MAX_RERANK_BATCH) so peak RAM stays bounded.
    """
    if not docs:
        return docs

    # Hard cap — avoids OOM when many candidates flow in
    docs = docs[:_MAX_RERANK_CANDIDATES]

    reranker = get_reranker()
    # Score against the scheme-name-stripped query; see rerank_query above.
    rq = rerank_query(query)
    pairs = [(rq, doc.page_content) for doc in docs]

    # Batched prediction to limit peak memory per forward-pass
    all_scores = []
    for start in range(0, len(pairs), _MAX_RERANK_BATCH):
        batch = pairs[start : start + _MAX_RERANK_BATCH]
        batch_scores = reranker.predict(batch)
        all_scores.extend(batch_scores)
        gc.collect()

    scored = sorted(zip(all_scores, docs), key=lambda x: x[0], reverse=True)
    print(f"[Reranker] Scores: {[round(float(s), 3) for s, _ in scored[:top_k]]}", flush=True)
    return [doc for _, doc in scored[:top_k]]


# ---------------------------------------------------------------------------
# Upgrade 1 — BM25 Hybrid Search
# ---------------------------------------------------------------------------
# Tokenisation for the sparse channel.
#
# This used to be `text.lower().split()`, which leaves punctuation attached to
# the token: "PM-JAY," in a document and "PM-JAY" in a query are then different
# terms and never match. That defeats the reason BM25 is in this pipeline at
# all. Policy prose names the scheme and its acronyms (SHA, TMS, NABH, EHCP)
# mid-sentence, where they are nearly always followed by a comma or full stop,
# so the terms an encoder is *least* likely to know were exactly the terms the
# sparse channel was dropping. On a representative corpus sentence the old
# tokeniser matched only "is", "the" and "cover", losing both "pm-jay" and
# "lakh" to trailing punctuation while retaining two stopwords.
#
# Four normalisations, applied identically at index time and query time:
#   1. tokens are cut on non-alphanumerics but keep internal hyphens and
#      apostrophes, so "pm-jay." -> "pm-jay" and "hospital's" stays one term;
#   2. a hyphenated token also emits its parts, so a query written "PM JAY"
#      still reaches a document written "PM-JAY";
#   3. thousands separators inside numbers are stripped, so a package rate
#      written "1,052" matches a query asking about "1052";
#   4. English function words are dropped. IDF already discounts them, but they
#      still count toward the document length that BM25 divides by, which
#      penalises precisely the long clause-heavy sentences that policy
#      definitions are written in. Negations ("no", "not", "nor") are
#      deliberately KEPT: in a corpus where exclusions are the answer to many
#      questions, they are not noise.
#
# Morphological folding is deliberately minimal — the two plural forms below and
# nothing else — and is never applied to a token written in ALL CAPS in the
# source, so acronyms survive intact. A full Porter stemmer would need a new
# dependency and folds distinctions this corpus relies on.
_BM25_TOKEN_RE = _re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")
_BM25_NUM_SEP_RE = _re.compile(r"(?<=\d),(?=\d)")
_BM25_STOPWORDS = frozenset("""
a an the and or but if then than that this these those of in on at to for from
by with without into onto upon as is are was were be been being am do does did
doing have has had having will would shall should can could may might must
it its he she his her him they them their there here we us our you your i me my
what which who whom whose when where why how all any both each more most other
some such only own same so too very
""".split())


def _bm25_singularise(tok: str) -> str:
    """Fold the two plural forms it is safe to fold in this corpus.

    "beneficiaries" -> "beneficiary" and "hospitals" -> "hospital", while the
    -ss/-us/-is/-as endings that mark singular nouns here ("process", "status",
    "analysis") are left alone.
    """
    if len(tok) > 4 and tok.endswith("ies"):
        return tok[:-3] + "y"
    if len(tok) > 3 and tok.endswith("s") and not tok.endswith(("ss", "us", "is", "as")):
        return tok[:-1]
    return tok


def bm25_tokenize(text: str) -> list:
    """Normalise text into BM25 terms. Used for BOTH indexing and querying.

    Indexing and querying must share this function: a normalisation applied to
    only one side silently removes the term from the vocabulary they have in
    common, which is the failure this replaced.
    """
    tokens = []
    for raw in _BM25_TOKEN_RE.findall(_BM25_NUM_SEP_RE.sub("", text)):
        is_acronym = raw.isupper() and len(raw) > 1
        low = raw.lower()
        pieces = [low]
        if "-" in low:
            pieces.extend(p for p in low.split("-") if p)
        for piece in pieces:
            if piece in _BM25_STOPWORDS:
                continue
            if len(piece) < 2 and not piece.isdigit():
                continue
            tokens.append(piece if is_acronym else _bm25_singularise(piece))
    return tokens


def build_bm25_index(docs: list) -> None:
    """Build a BM25Okapi index over all stored chunks. Called once after vector store loads."""
    global _bm25_index, _bm25_docs
    _bm25_docs = docs
    tokenized = [bm25_tokenize(doc.page_content) for doc in docs]
    _bm25_index = BM25Okapi(tokenized)
    print(f"[BM25] Index built over {len(docs)} chunks.", flush=True)


def bm25_search(query: str, k: int = 10) -> list:
    """Sparse keyword search using BM25. Runs in parallel with semantic search."""
    if _bm25_index is None or not _bm25_docs:
        return []
    tokenized = bm25_tokenize(query)
    scores = _bm25_index.get_scores(tokenized)
    top_k = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    results = [(_bm25_docs[i], float(scores[i])) for i in top_k if scores[i] > 0]
    print(f"[BM25] Top scores: {[round(s, 3) for _, s in results[:5]]}", flush=True)
    return [doc for doc, _ in results]


# ---------------------------------------------------------------------------
# Upgrade 2 — Reciprocal Rank Fusion (RRF)
# ---------------------------------------------------------------------------
def reciprocal_rank_fusion(ranked_lists: list, k: int = 60) -> list:
    """Merge any number of ranked doc lists using the RRF formula (k=60 is standard)."""
    scores: dict = {}
    doc_map: dict = {}
    for ranked_list in ranked_lists:
        for rank, doc in enumerate(ranked_list):
            key = doc.page_content
            if key not in scores:
                scores[key] = 0.0
                doc_map[key] = doc
            scores[key] += 1.0 / (k + rank + 1)
    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    total_in = sum(len(l) for l in ranked_lists)
    print(f"[RRF] Fused {total_in} candidates -> {len(fused)} unique docs", flush=True)
    return [doc_map[key] for key, _ in fused]


# ---------------------------------------------------------------------------
# Upgrade 3 — Multi-Query Retrieval
# ---------------------------------------------------------------------------
def generate_multiple_queries(query: str, provider=None, model=None) -> list:
    """Use the LLM to generate 3 semantically-equivalent PM-JAY phrasings for better recall."""
    prompt = PromptTemplate.from_template(
        """You are a search assistant for PM-JAY (Ayushman Bharat) documents.
Generate 3 alternative search phrasings of this question using different PM-JAY terminology.
Return exactly 3 lines, one query per line. No numbering, no explanations.

Original question: {question}

Alternative queries:"""
    )
    try:
        llm = get_llm(provider=provider, model=model)
        output = (prompt | llm | StrOutputParser()).invoke({"question": query}).strip()
        variants = [l.strip() for l in output.splitlines() if l.strip()][:3]
        print(f"[MultiQuery] Variants: {variants}", flush=True)
        return variants if variants else [query]
    except Exception as e:
        print(f"[MultiQuery ERROR] {e}", flush=True)
        return [query]


# ---------------------------------------------------------------------------
# Upgrade 4 — Context Compression (local cosine similarity — no API cost)
# ---------------------------------------------------------------------------
# Sentences that RE-SCOPE a neighbouring claim: they attribute a benefit to a State
# or UT, restrict it, or except it. They score low against a user's question yet
# change what the adjacent sentence means, so compression must not drop them.
_SCOPE_QUALIFIER = _re.compile(
    r"state-funded|state government|Yojana|Administration|beyond the national"
    r"|not covered|excluded|however|except|provided that|subject to|only for"
    r"|limited (?:largely )?to|is funded by|at their own expense|state[-/ ]specific",
    _re.I)


def compress_context_local(query: str, chunks: list, embeddings_model, threshold: float = 0.30) -> str:
    """Extract only high-relevance sentences from chunks via local cosine similarity.

    Splits each chunk into sentences, embeds them with the same mpnet model already
    loaded in memory, and keeps sentences that score >= 0.30 cosine similarity with
    the query embedding, plus each kept sentence's immediate neighbours from the same
    chunk. Zero extra API calls.

    A neighbouring sentence is pulled in only when it looks like a SCOPE QUALIFIER
    ("Financially, the programme is fully state-funded under the MAA Yojana"). Such a
    sentence scores low against the user's question yet changes what the adjacent
    sentence means; dropping it while keeping the benefit it qualifies is how a State
    scheme gets reported as a PM-JAY entitlement. Gating on the qualifier pattern
    rather than pulling in every neighbour costs only ~1 percentage point of
    compression (24.3% vs 25.5% reduction over the 50-query test set), whereas an
    ungated window collapsed it to 7.7% and made this stage close to a no-op.

    The pattern is a documented heuristic, not a parser: it is English-only and will
    miss qualifiers phrased outside it.
    """
    if not chunks:
        return ""

    all_sentences = []
    sent_chunk = []          # index of the chunk each sentence came from
    for _ci, chunk in enumerate(chunks):
        # Short fragments are merged into the preceding sentence rather than dropped,
        # so terse but load-bearing statements ("Cover is Rs 5 lakh.") survive.
        merged: list = []
        for s in (s.strip() for s in _re.split(r"(?<=[.!?])\s+", chunk)):
            if not s:
                continue
            if merged and len(s) < 30:
                merged[-1] = f"{merged[-1]} {s}"
            else:
                merged.append(s)
        block = merged if merged else [chunk]
        all_sentences.extend(block)
        sent_chunk.extend([_ci] * len(block))

    if not all_sentences:
        return "\n\n".join(chunks)

    try:
        q_emb = np.array(embeddings_model.embed_query(query))
        s_embs = np.array(embeddings_model.embed_documents(all_sentences))
        # Vectorised cosine similarity
        norms = np.linalg.norm(s_embs, axis=1) * np.linalg.norm(q_emb) + 1e-8
        sims = np.dot(s_embs, q_emb) / norms

        keep_idx = {i for i, sim in enumerate(sims) if sim >= threshold}

        if not keep_idx:  # Fallback: top-5 by similarity
            keep_idx = {int(i) for i in np.argsort(sims)[-5:]}

        # Pull in a neighbour only when it re-scopes the sentence being kept, and only
        # from the same chunk -- bridging across chunks would splice unrelated passages.
        n_core = len(keep_idx)
        expanded = set(keep_idx)
        for i in keep_idx:
            for j in (i - 1, i + 1):
                if (0 <= j < len(all_sentences) and sent_chunk[j] == sent_chunk[i]
                        and _SCOPE_QUALIFIER.search(all_sentences[j])):
                    expanded.add(j)

        kept = [all_sentences[i] for i in sorted(expanded)]
        compressed = " ".join(kept)
        before = sum(len(c) for c in chunks)
        print(f"[Compression] {before} chars -> {len(compressed)} chars "
              f"({len(kept)}/{len(all_sentences)} sentences kept; "
              f"{n_core} over threshold + {len(kept) - n_core} neighbours)", flush=True)
        return compressed
    except Exception as e:
        print(f"[Compression ERROR] {e} -- using raw chunks", flush=True)
        return "\n\n".join(chunks)


# ---------------------------------------------------------------------------
# Upgrade 5 — Response Caching
# ---------------------------------------------------------------------------
def _request_signature(provider, model, language, use_multi_query) -> tuple:
    """Identify the answer-affecting request settings a cached answer is only valid for."""
    return (provider or "", model or "",
            (language or "English").strip().lower()[:2], bool(use_multi_query))


def _get_query_cache_key(query: str, embeddings_model, signature: tuple):
    """Return a cache key if a semantically near-identical query (≥0.95) was answered before.

    Only entries recorded under the same request signature are eligible: an answer
    generated in English by one model is not a valid hit for a Hindi request.
    """
    if not _RESPONSE_CACHE:
        return None
    try:
        q_emb = np.array(embeddings_model.embed_query(query))
        best_key, best_sim = None, 0.0
        for key, entry in _RESPONSE_CACHE.items():
            if entry[4] != signature:
                continue
            cached_emb = entry[3]
            sim = float(
                np.dot(q_emb, cached_emb)
                / (np.linalg.norm(q_emb) * np.linalg.norm(cached_emb) + 1e-8)
            )
            if sim > best_sim:
                best_sim, best_key = sim, key
        if best_sim >= 0.95:
            print(f"[Cache] HIT (sim={best_sim:.3f}) for: '{query}'", flush=True)
            return best_key
    except Exception as e:
        print(f"[Cache] Lookup error: {e}", flush=True)
    return None


def cache_response(query: str, result: tuple, embeddings_model, signature: tuple) -> None:
    """Store a (answer, sources, debug_info) tuple in the in-memory cache.

    Evicts the oldest entry when the cache exceeds _MAX_CACHE_ENTRIES to
    prevent unbounded memory growth across many queries.
    """
    try:
        # Evict oldest entry if at capacity
        if len(_RESPONSE_CACHE) >= _MAX_CACHE_ENTRIES:
            oldest_key = next(iter(_RESPONSE_CACHE))
            del _RESPONSE_CACHE[oldest_key]
            print(f"[Cache] Evicted oldest entry. Cache size: {len(_RESPONSE_CACHE)}", flush=True)

        q_emb = np.array(embeddings_model.embed_query(query))
        answer, sources, debug_info = result
        _RESPONSE_CACHE[(signature, query)] = (answer, sources, debug_info, q_emb, signature)
        print(f"[Cache] Stored. Cache size: {len(_RESPONSE_CACHE)}", flush=True)
    except Exception as e:
        print(f"[Cache] Store error: {e}", flush=True)


# ---------------------------------------------------------------------------
# PDF loading — pymupdf (cleaner than PyPDFLoader)
# ---------------------------------------------------------------------------
def load_documents() -> list:
    """Load PDFs with pymupdf for clean, structure-preserving extraction."""
    pdf_files = glob.glob(os.path.join(DATA_PATH, "*.pdf"))
    if not pdf_files:
        print(f"[PDFLoader] Warning: no PDFs found in {DATA_PATH}")
    documents = []
    for pdf_path in pdf_files:
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                text = doc[page_num].get_text("text")
                if text.strip():
                    documents.append(Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path,
                            "filename": os.path.basename(pdf_path),
                            "page": page_num + 1,
                        },
                    ))
            doc.close()
        except Exception as e:
            print(f"[PDFLoader] Error: {pdf_path}: {e}", flush=True)
    print(f"[PDFLoader] {len(documents)} pages from {len(pdf_files)} PDFs", flush=True)
    return documents


def split_documents(documents: list) -> list:
    """Chunk at 800 chars / 200 overlap for richer, less-fragmented chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=200,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)


# ---------------------------------------------------------------------------
# Chunk quality filter
# ---------------------------------------------------------------------------
_PDF_LIGATURES = "\uFB00\uFB01\uFB02\uFB03\uFB04\uFB05\uFB06"


def _sanitize_text(text: str) -> str:
    """Replace PDF ligature characters with ASCII equivalents."""
    for lig, rep in {"\uFB00": "ff", "\uFB01": "fi", "\uFB02": "fl",
                     "\uFB03": "ffi", "\uFB04": "ffl", "\uFB05": "st", "\uFB06": "st"}.items():
        text = text.replace(lig, rep)
    return text


def _is_garbage_chunk(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True
    if stripped[0] in _PDF_LIGATURES:
        return True
    sanitized = _sanitize_text(stripped)
    non_space = sanitized.replace(" ", "").replace("\n", "")
    if not non_space:
        return True
    if sum(c.isdigit() for c in non_space) / len(non_space) > 0.35:
        return True
    words = [w.strip(".,;:()") for w in sanitized.split() if any(c.isalpha() for c in w)]
    if len(words) < 25:
        return True
    if sum(len(w) for w in words) / len(words) < 3.5:
        return True
    if sum(1 for w in words if len(w) <= 3) / len(words) > 0.60:
        return True
    # Page headers/footers from pymupdf (e.g. "Page 5 of 91\nFor latest information...")
    lower = sanitized.lower()
    if "for latest information please refer" in lower:
        return True
    if "page " in lower and " of " in lower and len(words) < 40:
        # Short chunk dominated by a page reference
        return True

    return False


def filter_chunks(chunks: list) -> list:
    before = len(chunks)
    good = [c for c in chunks if not _is_garbage_chunk(c.page_content)]
    print(f"[ChunkFilter] Kept {len(good)}/{before} chunks.", flush=True)
    return good


# ---------------------------------------------------------------------------
# Vector store
# ---------------------------------------------------------------------------
def _build_bm25_from_store(vs) -> None:
    """Extract all chunks from an existing ChromaDB store and build a BM25 index."""
    try:
        result = vs._collection.get(include=["documents", "metadatas"])
        all_docs = [
            Document(page_content=text, metadata=meta or {})
            for text, meta in zip(result["documents"], result["metadatas"])
        ]
        build_bm25_index(all_docs)
    except Exception as e:
        print(f"[BM25] Failed to build index from store: {e}", flush=True)


def create_vector_store():
    """Build or load ChromaDB with all-mpnet-base-v2 embeddings.

    Also persists the embeddings model as a module-level singleton (used by
    context compression and response caching) and builds the BM25 index.
    """
    global _embeddings_model
    embeddings = get_embeddings()
    _embeddings_model = embeddings          # store singleton for compression + cache
    os.makedirs(CHROMA_PATH, exist_ok=True)
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    vs = None
    try:
        col = client.get_collection(_COLLECTION_NAME)
        if col.count() > 0:
            print(f"[VectorStore] Loaded {col.count()} chunks from disk.", flush=True)
            vs = Chroma(client=client, collection_name=_COLLECTION_NAME,
                        embedding_function=embeddings)
    except Exception:
        pass

    if vs is None:
        print("[VectorStore] Building new index...", flush=True)
        docs = load_documents()
        if not docs:
            raise ValueError("No PDFs in ./data/")
        chunks = filter_chunks(split_documents(docs))
        print(f"[VectorStore] Indexing {len(chunks)} chunks...", flush=True)
        import gc
        _BATCH = 50  # small batches to avoid OOM kill on CPU-only machines
        vs = Chroma.from_documents(
            documents=chunks[:_BATCH], embedding=embeddings,
            client=client, collection_name=_COLLECTION_NAME,
        )
        gc.collect()
        n_batches = -(-len(chunks) // _BATCH)  # ceiling division
        for i in range(_BATCH, len(chunks), _BATCH):
            batch_num = i // _BATCH + 1
            print(f"[VectorStore] Indexing batch {batch_num}/{n_batches}...", flush=True)
            vs.add_documents(chunks[i : i + _BATCH])
            gc.collect()
        print(f"[VectorStore] Done. Path: {CHROMA_PATH}", flush=True)

    # Build BM25 index from all stored chunks
    _build_bm25_from_store(vs)
    return vs


# ---------------------------------------------------------------------------
# Query pipeline
# ---------------------------------------------------------------------------
_RESOLVER_PROMPT = PromptTemplate.from_template(
    """You rewrite follow-up questions about PM-JAY (Ayushman Bharat) into standalone questions.

Using the previous questions for context, rewrite the follow-up so it can be understood
on its own, resolving pronouns and references ("it", "that", "the process") into the
concrete PM-JAY subject they refer to.

Return ONLY the rewritten question — one line, no explanation, no quotes.
If the follow-up is already standalone, return it unchanged.

Previous questions:
{history}

Follow-up: {question}

Standalone question:"""
)


def resolve_query(query: str, chat_history: list,
                  provider: str = None, model: str = None) -> str:
    """Rewrite a vague or anaphoric follow-up into a standalone query.

    Uses a lightweight LLM call for reference resolution; on any failure it falls
    back to concatenating the recent user turns so retrieval still gets the context.
    """
    vague_triggers = ["it", "this", "that", "they", "them", "the process",
                      "the scheme", "the criteria", "the benefit", "explain more",
                      "tell me more", "and what", "also"]
    words = query.lower().split()
    is_vague = len(words) <= 6 or any(t in query.lower() for t in vague_triggers)
    if not (is_vague and chat_history):
        return query

    prior = [m["content"] for m in chat_history if m["role"] == "user"][-3:]
    if not prior:
        return query

    heuristic = " | ".join(prior) + " -> " + query
    try:
        llm = get_llm(provider=provider, model=model)
        resolved = (_RESOLVER_PROMPT | llm | StrOutputParser()).invoke(
            {"history": "\n".join(f"- {p}" for p in prior), "question": query}
        ).strip().splitlines()[0].strip().strip('"')
        if not resolved:
            raise ValueError("empty resolution")
        print(f"[QueryResolver] '{query}' -> '{resolved}'", flush=True)
        return resolved
    except Exception as e:
        print(f"[QueryResolver ERROR] {e} -- using history concatenation", flush=True)
        return heuristic


def detect_question_type(query: str) -> str:
    """Return 'process' | 'eligibility' | 'comparison' | 'factual'."""
    q = query.lower()
    if any(w in q for w in ["how", "steps", "process", "apply", "register",
                             "procedure", "enroll", "empanel"]):
        return "process"
    if any(w in q for w in ["who", "eligible", "qualify", "criteria",
                             "entitled", "benefit from"]):
        return "eligibility"
    if any(w in q for w in ["difference", " vs ", "versus", "compare"]):
        return "comparison"
    return "factual"


def expand_query(query: str, provider: str = None, model: str = None) -> str:
    """Rewrite query to PM-JAY domain terms for better retrieval."""
    prompt = PromptTemplate.from_template(
        """You are a search query optimizer for PM-JAY (Ayushman Bharat) documents.

Rewrite the user question into a concise search query using specific PM-JAY terminology.
Return ONLY the rewritten query — no explanation, no quotes, one line.

IMPORTANT: Distinguish between two different "application" meanings:
- "apply for the scheme / enroll / get Ayushman card" → use enrollment/registration terms
- "apply for treatment / hospital admission / claims" → use hospital/claims terms

Examples:
- "what is the process of application?" -> beneficiary enrollment registration Ayushman card SECC eligibility verification
- "how to apply for ayushman bharat?" -> beneficiary enrollment registration Ayushman card how to join PM-JAY
- "how do I register for PM-JAY?" -> beneficiary registration enrollment Ayushman card Common Service Centre
- "how to enroll?" -> beneficiary enrollment registration SECC eligibility PM-JAY Ayushman card
- "who are eligible?" -> eligible beneficiaries SECC database criteria families PM-JAY
- "what benefits are covered?" -> medical benefits health packages treatment coverage AB PM-JAY
- "what is the hospital empanelment process?" -> hospital empanelment HEM registration procedure steps SHA
- "how are claims settled?" -> claim adjudication settlement reimbursement process TMS hospital
- "what is PM-JAY?" -> Ayushman Bharat PM-JAY scheme overview health insurance coverage
- "what is the treatment process at hospital?" -> beneficiary E-card BIS verification TMS cashless treatment EHCP

User question: {question}

Rewritten search query:"""
    )
    try:
        llm = get_llm(provider=provider, model=model)
        expanded = (prompt | llm | StrOutputParser()).invoke(
            {"question": query}).strip().splitlines()[0]
        print(f"[QueryExpansion] '{query}' -> '{expanded}'", flush=True)
        return expanded
    except Exception as e:
        print(f"[QueryExpansion ERROR] {e}", flush=True)
        return query


def keyword_search(query: str, vector_store, k: int = 4) -> list:
    """Keyword fallback using ChromaDB $contains."""
    stop = {"what", "is", "the", "are", "how", "does", "can", "for",
            "and", "of", "in", "a", "an"}
    keywords = [w.strip("?.,!").lower() for w in query.split()
                if len(w.strip("?.,!")) > 3 and w.lower().strip("?.,!") not in stop]
    seen, docs = set(), []
    for kw in keywords[:3]:
        try:
            res = vector_store._collection.get(
                where_document={"$contains": kw}, limit=k,
                include=["documents", "metadatas"])
            for text, meta in zip(res["documents"], res["metadatas"]):
                if text not in seen:
                    seen.add(text)
                    docs.append(Document(page_content=text, metadata=meta or {}))
        except Exception as e:
            print(f"[KeywordSearch] '{kw}' error: {e}", flush=True)
    print(f"[KeywordSearch] {len(docs)} chunks for {keywords[:3]}", flush=True)
    return docs[:k]


_SCORE_THRESHOLD = 0.80   # L2 distance; lower = more similar
_MAX_CONTEXT_CHARS = 3500


def retrieve_context(query, vector_store, k=10, provider=None, model=None,
                     use_multi_query=False):
    """Hybrid BM25+Semantic → RRF → cross-encoder rerank → local compression.

    Upgrades applied here:
      1. BM25 sparse search runs in parallel with every semantic search.
      2. Reciprocal Rank Fusion merges all ranked lists into a single ordering.
      3. Multi-query (optional): LLM generates 3 variants; each gets its own search.
      4. Context compression: only high-cosine-sim sentences from top-4 chunks are kept.
    """
    # ── Step 1: Determine query variants ──────────────────────────────────────
    # The original query is always retained alongside any LLM-generated variants,
    # so multi-query can only add recall, never lose the user's own phrasing.
    query_variants = [query]
    if use_multi_query:
        for v in generate_multiple_queries(query, provider=provider, model=model):
            if v and v not in query_variants:
                query_variants.append(v)

    # Primary expansion (always done on original query for debug logging)
    expanded_primary = expand_query(query, provider=provider, model=model)

    # ── Step 2: Parallel BM25 + Semantic search for each variant ─────────────
    all_ranked_lists = []

    for variant in query_variants:
        if variant == query:
            expanded = expanded_primary
        else:
            expanded = expand_query(variant, provider=provider, model=model)
        search_q = f"Ayushman Bharat PM-JAY {expanded}"

        sem_results = vector_store.similarity_search_with_score(search_q, k=k)
        sem_docs = [doc for doc, s in sem_results if s <= _SCORE_THRESHOLD]
        print(f"[Retrieval] Semantic '{variant[:50]}': "
              f"{len(sem_docs)}/{len(sem_results)} passed L2 threshold", flush=True)
        if sem_docs:
            all_ranked_lists.append(sem_docs)

        # Sparse half of the dual index — runs for every variant (fast, no API call)
        bm25_docs = bm25_search(variant, k=k)
        if bm25_docs:
            all_ranked_lists.append(bm25_docs)

    # ── Step 3: RRF fusion ────────────────────────────────────────────────────
    candidates = reciprocal_rank_fusion(all_ranked_lists) if all_ranked_lists else []

    # ── Step 4: Keyword fallback if sparse ────────────────────────────────────
    if len(candidates) < 3:
        existing = {d.page_content for d in candidates}
        kw_docs = keyword_search(query, vector_store, k=4)
        candidates += [d for d in kw_docs if d.page_content not in existing]

    # ── Step 5: Full fallback if completely empty ─────────────────────────────
    if not candidates:
        print("[Retrieval] All searches returned 0 results — retrying with original",
              flush=True)
        raw = vector_store.similarity_search_with_score(query, k=k)
        candidates = [doc for doc, s in raw if s <= _SCORE_THRESHOLD]
        if not candidates:
            candidates = [doc for doc, _ in raw[:3]]
            print("[Retrieval] Threshold override — using top-3 by score", flush=True)

    # ── Step 6: Cross-encoder rerank (top-4) ─────────────────────────────────
    # Trim candidates before reranking to avoid OOM on the cross-encoder
    candidates = candidates[:_MAX_RERANK_CANDIDATES]
    reranked = rerank_docs(query, candidates, top_k=4) if candidates else []

    # Debug info
    debug_chunks = [
        {"score": "rrf", "preview": doc.page_content[:200]}
        for doc in candidates[:10]
    ]

    if not reranked:
        return "", [], debug_chunks, expanded_primary, []

    # ── Step 7: Context compression (local cosine similarity) ────────────────
    raw_chunks = [d.page_content for d in reranked]
    if _embeddings_model is not None:
        context = compress_context_local(query, raw_chunks, _embeddings_model)
    else:
        # Fallback: raw join with char cap
        joined = "\n\n".join(raw_chunks)
        context = joined[:_MAX_CONTEXT_CHARS]

    if len(context) > _MAX_CONTEXT_CHARS:
        context = context[:_MAX_CONTEXT_CHARS]
    context = _sanitize_text(context)
    print(f"[Retrieval] Final context: {len(context)} chars from {len(reranked)} chunks",
          flush=True)

    sources = list({os.path.basename(d.metadata.get("source", ""))
                    for d in reranked if d.metadata.get("source")})

    citations = []
    for doc in reranked[:2]:
        fname = os.path.basename(doc.metadata.get("source", ""))
        page = doc.metadata.get("page", "?")
        if fname:
            citations.append(f"{fname}, p.{page}")

    return context, sources, debug_chunks, expanded_primary, citations


# ---------------------------------------------------------------------------
# Answer generation
# ---------------------------------------------------------------------------
_PROMPT_RULES = """\
You are a precise assistant for Ayushman Bharat PM-JAY documents.
Answer ONLY from the context below. Rules:
1. No repeated points.
2. Stay strictly on-topic.
3. No headings like "Key Features" or "Challenges".
4. No generic padding.
5. You may INFER a challenge, issue, or difficulty that a process description in the
   context directly implies (e.g. if a process requires recovery of excess payments,
   that IS a challenge for hospitals). The exact word need not appear.
   This licence covers commentary on PROCESSES ONLY. Never infer, extrapolate or
   generalise an entitlement, benefit, eligibility rule, amount, rate, time limit or
   count. State those only if they appear in the context, and carry their qualifiers
   across exactly: if the context says "largely", do not write "only"; if it names one
   certification tier, do not generalise to all tiers; if it gives a field list, do not
   add fields to it.
6. SCHEME SCOPE. These documents describe the national AB PM-JAY scheme AND separate
   State/UT schemes that sit alongside it. If the context attributes something to a
   state, a state government, a named state scheme (for example MAA Yojana), a UT
   administration, or describes it as "state-funded" or "beyond the national package",
   you MUST name that scope in your answer or leave the point out entirely. Never
   present a State or UT benefit as a PM-JAY entitlement.
7. If context has absolutely zero relevance → output only: [NO_INFO]
"""

_FORMAT_HINTS = {
    "process":     "Format: numbered steps (1. 2. 3. …), max 5 steps.",
    "eligibility": "Format: 3-5 bullet points on who qualifies and the criteria.",
    "comparison":  "Format: 2-4 paired bullet points comparing the two.",
    "factual":     "Format: 2-4 concise bullet points directly answering the question.",
}


def generate_answer(query, context, provider=None, model=None,
                    language="English", chat_history=None):
    """Type-aware answer with conversation memory. Returns (answer, raw)."""
    if not context.strip():
        return "Not available in documents.", ""

    lang_note = ""
    if language and language.lower().startswith("hi"):
        lang_note = ("\n\nIMPORTANT: Answer in Hindi. "
                     "Use 'दस्तावेज़ों में उपलब्ध नहीं है.' as the [NO_INFO] fallback.")

    q_type = detect_question_type(query)
    fmt_hint = _FORMAT_HINTS.get(q_type, _FORMAT_HINTS["factual"])
    print(f"[QuestionType] {q_type}", flush=True)

    # Conversation memory — last 2 Q&A pairs
    history_block = ""
    if chat_history:
        msgs = [m for m in chat_history if m["role"] in ("user", "assistant")]
        pairs = []
        for i in range(len(msgs) - 1):
            if msgs[i]["role"] == "user" and msgs[i + 1]["role"] == "assistant":
                pairs.append((msgs[i]["content"][:150],
                               msgs[i + 1].get("answer_text", "")[:150]))
        if pairs:
            lines = ["Previous Q&A (for context only):"]
            for q, a in pairs[-2:]:
                lines += [f"Q: {q}", f"A: {a}", ""]
            history_block = "\n".join(lines) + "\n"

    template = (
        _PROMPT_RULES + "\n" + fmt_hint + "\n\n"
        "{history}"
        "Context:\n{context}\n\n"
        "Question: {question}\n\n"
        "Answer:" + lang_note
    )

    prompt = PromptTemplate.from_template(template)
    llm = get_llm(provider=provider, model=model)
    chain = prompt | llm | StrOutputParser()

    try:
        raw = chain.invoke({"context": context, "question": query,
                            "history": history_block}).strip()
    except Exception as e:
        err = str(e).lower()
        if "429" in err or "quota" in err or "resource_exhausted" in err:
            return "⚠️ API quota exceeded. Try again in a minute or switch model.", str(e)
        if "401" in err or "403" in err or "api_key" in err or "invalid_argument" in err:
            return "⚠️ Invalid API key. Check the sidebar.", str(e)
        if "404" in err or "not_found" in err:
            return "⚠️ Model not found. Try another model.", str(e)
        return f"⚠️ LLM error: {str(e)[:200]}", str(e)

    safe = raw.encode("ascii", errors="replace").decode("ascii")
    print(f"[LLM Raw]\n{safe}", flush=True)

    # Strip lines containing system error strings or hallucination markers
    _HALLUCINATION_MARKERS = [
        "api quota", "api key", "switch to a different model", "try again in a minute",
        "not available in document", "language model", "as an ai", "i cannot",
        "i don't have", "i do not have",
    ]
    lines = raw.splitlines()
    clean_lines = [
        l for l in lines
        if not any(m in l.lower() for m in _HALLUCINATION_MARKERS)
    ]
    if len(clean_lines) < len(lines):
        removed = len(lines) - len(clean_lines)
        print(f"[HallucinationFilter] Removed {removed} line(s)", flush=True)
    raw = "\n".join(clean_lines).strip()
    if not raw:
        fb = "Not available in documents."
        if language and language.lower().startswith("hi"):
            fb = "दस्तावेज़ों में उपलब्ध नहीं है."
        return fb, raw

    # Re-number bullet points so they always start at 1 (no gaps after filtering)
    import re as _re
    renumbered, counter = [], 1
    for line in raw.splitlines():
        if _re.match(r"^\d+\.", line.strip()):
            line = _re.sub(r"^\d+\.", f"{counter}.", line.strip())
            counter += 1
        renumbered.append(line)
    raw = "\n".join(renumbered)

    # Repetition loop guard
    words = raw.split()
    for s in range(min(len(words) - 6, 30)):
        phrase = " ".join(words[s:s + 6])
        if raw.count(phrase) > 3:
            print(f"[RepetitionDetected] '{phrase}'", flush=True)
            fb = "Not available in documents."
            if language and language.lower().startswith("hi"):
                fb = "दस्तावेज़ों में उपलब्ध नहीं है."
            return fb, raw

    # [NO_INFO] anywhere
    if "[NO_INFO]" in raw:
        before = raw.split("[NO_INFO]")[0].strip()
        mw = [w for w in before.split() if w.startswith(("*", "-")) or len(w) > 3]
        if len(mw) >= 5:
            lines = before.splitlines()
            bullets = [l for l in lines if l.strip().startswith(
                ("*", "-", "•", "1", "2", "3", "4", "5"))]
            if bullets:
                return "\n".join(bullets), raw
        fb = "Not available in documents."
        if language and language.lower().startswith("hi"):
            fb = "दस्तावेज़ों में उपलब्ध नहीं है."
        return fb, raw

    if any(p in raw.lower() for p in ["<|", "start_header"]):
        return "Not available in documents.", raw

    return raw, raw


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
def process_query(query, vector_store, provider=None, model=None,
                  chat_history=None, language="English", use_multi_query=False):
    """Full pipeline: resolve → cache check → retrieve → generate → cache store."""

    # Resolution happens before the cache lookup so that an identical-looking
    # follow-up ("tell me more") in two different conversations cannot collide.
    resolved = resolve_query(query, chat_history or [], provider=provider, model=model)
    signature = _request_signature(provider, model, language, use_multi_query)

    # ── Upgrade 5: Cache check ─────────────────────────────────────────────
    if _embeddings_model is not None and _RESPONSE_CACHE:
        cache_key = _get_query_cache_key(resolved, _embeddings_model, signature)
        if cache_key is not None:
            cached_answer, cached_sources, cached_debug = _RESPONSE_CACHE[cache_key][:3]
            return cached_answer, cached_sources, {**cached_debug, "cache_hit": True}

    context, sources, debug_chunks, expanded, citations = retrieve_context(
        resolved, vector_store, provider=provider, model=model,
        use_multi_query=use_multi_query)

    debug_info = {
        "resolved_query": resolved,
        "expanded_query": expanded,
        "context": context,
        "chunks": debug_chunks,
        "llm_raw": None,
        "citations": citations,
        "cache_hit": False,
    }

    if not context:
        fb = "Not available in documents."
        if language and language.lower().startswith("hi"):
            fb = "दस्तावेज़ों में उपलब्ध नहीं है."
        return fb, [], debug_info

    answer, llm_raw = generate_answer(
        query, context,
        provider=provider, model=model,
        language=language, chat_history=chat_history,
    )
    debug_info["llm_raw"] = llm_raw

    if answer.strip() == "[NO_INFO]" or "not available in documents" in answer.lower():
        fb = "Not available in documents."
        if language and language.lower().startswith("hi"):
            fb = "दस्तावेज़ों में उपलब्ध नहीं है."
        return fb, [], debug_info

    # ── Upgrade 5: Cache store ─────────────────────────────────────────────
    if _embeddings_model is not None:
        cache_response(resolved, (answer, sources, debug_info), _embeddings_model, signature)

    return answer, sources, debug_info