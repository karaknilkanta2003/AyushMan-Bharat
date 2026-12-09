"""
eval_metrics.py
================
Computes REAL retrieval metrics from the live PM-JAY ChromaDB.

No LLM API key required. Query expansion is supplied as STATIC per-query strings
in TEST_SET["expanded"], written to mirror what rag_pipeline.expand_query()'s
few-shot prompt produces. This keeps the retrieval benchmark deterministic and
free to re-run; only faithfulness_check.py calls a live LLM.

Relevance grading
-----------------
For each query, every configuration's candidate pool is unioned into a single
shared pool. Each pooled chunk is graded 0-3 by cosine similarity to the query's
ideal answer, using an absolute floor plus percentile bins computed ONCE over
that shared pool. Grading a shared pool (rather than each configuration's own
pool) is what makes Context Precision and NDCG comparable across configurations.

Metrics computed per configuration:
  - Context Precision  : fraction of returned chunks with relevance grade >= 1
  - Keyword Recall     : fraction of GT keywords found in the final context string
  - NDCG@K             : DCG of the returned chunks over the IDCG of the best K
                         chunks available anywhere in the shared pool
  - Context Relevance  : cosine sim between query and post-compression context
  - Ctx-Answer Align.  : cosine sim between ideal answer and post-compression context

Configurations:
  1. Full System        (static expansion + reranking)
  2. w/o Expansion      (raw query + reranking)
  3. w/o Reranking      (static expansion + top-4 by L2)
  4. Baseline           (raw query + top-4 by L2)
  5. Upgraded           (BM25 + RRF + rerank + compression), tau and top-K swept
  6. Upgraded +exp      (as above, plus the same static expansion as config 1),
                        which isolates expansion from the BM25/RRF/compression change
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import bootstrap, result
bootstrap()


import gc
import os, sys, math, json
import numpy as np
from scipy import stats as scipy_stats

os.environ["TRANSFORMERS_VERBOSITY"]        = "error"
os.environ["TOKENIZERS_PARALLELISM"]        = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["CUDA_VISIBLE_DEVICES"]          = ""

import warnings; warnings.filterwarnings("ignore")

import rag_pipeline as _rp
from rag_pipeline import (
    create_vector_store, get_reranker,
    keyword_search, _SCORE_THRESHOLD,
    bm25_search, reciprocal_rank_fusion, compress_context_local,
)
from langchain_core.documents import Document

# ── Constants ────────────────────────────────────────────────────────────────
TOP_K_SEARCH  = 10
TOP_K_CONTEXT = 4

# ── Test set: queries + static expansions + ground-truth keywords ─────────────
# Static expansions mirror what the LLM expansion prompt produces
# (based on examples hard-coded in rag_pipeline.py expand_query prompt).
TEST_SET = [
    {
        "query":    "What is the annual health cover provided under PM-JAY?",
        "expanded": "health cover Rs 5 lakh per family per year AB PM-JAY coverage limit hospitalization",
        "gt_kw":    ["5 lakh", "health cover", "family", "year", "hospitalization"],
        "category": "factual",
        "ideal":    "PM-JAY provides Rs 5 lakh health cover per family per year for secondary and tertiary hospitalization.",
    },
    {
        "query":    "Who is eligible for Ayushman Bharat PM-JAY?",
        "expanded": "eligible beneficiaries SECC database criteria socioeconomic deprived families PM-JAY",
        "gt_kw":    ["SECC", "socio economic", "deprived", "rural", "urban", "eligible"],
        "category": "eligibility",
        "ideal":    "Beneficiaries are identified from SECC database covering deprived rural and urban occupational category families.",
    },
    {
        "query":    "How does a hospital get empaneled under PM-JAY?",
        "expanded": "hospital empanelment HEM registration procedure steps SHA criteria application",
        "gt_kw":    ["empanel", "HEM", "criteria", "SHA", "application", "registration"],
        "category": "process",
        "ideal":    "Hospitals apply through the HEM portal, meet criteria set by SHA, and get empaneled after verification.",
    },
    {
        "query":    "What is the claim settlement process for hospitals?",
        "expanded": "claim adjudication settlement reimbursement process TMS hospital pre-authorization discharge",
        "gt_kw":    ["claim", "pre-authorization", "adjudication", "TMS", "settlement", "discharge"],
        "category": "process",
        "ideal":    "Hospitals submit claims via TMS after discharge; claims are adjudicated and settled within turn-around time.",
    },
    {
        "query":    "What documents are needed for PM-JAY beneficiary identification?",
        "expanded": "beneficiary identification documents Aadhaar SECC verification Ayushman card eligibility",
        "gt_kw":    ["aadhaar", "ration card", "SECC", "verification", "beneficiary", "card"],
        "category": "factual",
        "ideal":    "Beneficiaries are verified using Aadhaar or ration card matched against SECC database for Ayushman card issuance.",
    },
    {
        "query":    "How does the pre-authorization process work at empaneled hospitals?",
        "expanded": "pre-authorization code insurer TMS approval EHCP cashless treatment beneficiary hospital",
        "gt_kw":    ["pre-authorization", "code", "insurer", "TMS", "approval", "cashless"],
        "category": "process",
        "ideal":    "Pre-authorization code is generated in TMS by the insurer/trust after verifying the beneficiary and treatment eligibility.",
    },
    {
        "query":    "What health packages are covered under PM-JAY?",
        "expanded": "health benefit package HBP surgical medical day care procedures covered AB PM-JAY",
        "gt_kw":    ["health benefit package", "HBP", "surgical", "medical", "day care", "package"],
        "category": "factual",
        "ideal":    "PM-JAY covers medical, surgical, and day-care Health Benefit Packages across secondary and tertiary care.",
    },
    {
        "query":    "What is the role of State Health Agencies in implementing PM-JAY?",
        "expanded": "SHA state health agency implementation empanelment grievance fund flow oversight",
        "gt_kw":    ["SHA", "state health agency", "implementation", "empanelment", "grievance"],
        "category": "factual",
        "ideal":    "SHAs oversee empanelment, fund flow, grievance redressal and scheme implementation at state level.",
    },
    {
        "query":    "How can a beneficiary register a grievance under PM-JAY?",
        "expanded": "beneficiary grievance complaint helpline 14555 redressal mechanism PM-JAY",
        "gt_kw":    ["grievance", "complaint", "helpline", "14555", "redressal"],
        "category": "process",
        "ideal":    "Beneficiaries can call helpline 14555 or approach SHA grievance cells to register complaints under PM-JAY.",
    },
    {
        "query":    "What anti-fraud measures are in place under PM-JAY?",
        "expanded": "fraud detection anti-fraud audit deempanelment penalty recovery PM-JAY measures",
        "gt_kw":    ["fraud", "detection", "anti-fraud", "audit", "deempanel", "penalty"],
        "category": "factual",
        "ideal":    "PM-JAY uses anti-fraud guidelines, audits, deempanelment, and recovery of excess payments to deter fraud.",
    },
    {
        "query":    "What challenges do hospitals face processing claims through TMS?",
        "expanded": "claim adjudication settlement reimbursement TMS hospital challenges documentation",
        "gt_kw":    ["TMS", "claim", "hospital", "challenge", "documentation", "settlement"],
        "category": "factual",
        "ideal":    "Hospitals face documentation compliance challenges, claim rejection due to incomplete entries, and TMS technical issues.",
    },
    {
        "query":    "What is the coverage for senior citizens aged 70 and above?",
        "expanded": "senior citizens 70 years above health coverage Ayushman Vay Vandana Card AB PM-JAY",
        "gt_kw":    ["70 years", "senior citizen", "vay vandana", "coverage", "5 lakh"],
        "category": "factual",
        "ideal":    "Citizens 70+ get Rs 5 lakh free coverage irrespective of income via Ayushman Vay Vandana Card from Oct 2024.",
    },
    {'query': 'Is PM-JAY a cashless scheme?', 'expanded': 'cashless paperless treatment hospital PM-JAY AB', 'gt_kw': ['cashless', 'paperless', 'treatment'], 'category': 'factual', 'ideal': 'Yes, PM-JAY provides cashless and paperless access to services at empaneled hospitals.'},
    {'query': 'What is the role of Pradhan Mantri Arogya Mitra (PMAM)?', 'expanded': 'Pradhan Mantri Arogya Mitra PMAM role help desk beneficiary hospital', 'gt_kw': ['PMAM', 'help desk', 'facilitate', 'beneficiary'], 'category': 'factual', 'ideal': 'PMAMs operate the help desk at hospitals to facilitate beneficiary verification and claim processing.'},
    {'query': 'Does PM-JAY cover pre-existing diseases?', 'expanded': 'pre-existing diseases covered PM-JAY day one treatment', 'gt_kw': ['pre-existing', 'covered', 'day one'], 'category': 'factual', 'ideal': 'Yes, all pre-existing diseases are covered from day one of the policy.'},
    {'query': 'What is the family size cap under PM-JAY?', 'expanded': 'family size limit cap members PM-JAY age gender', 'gt_kw': ['no cap', 'family size', 'age', 'gender'], 'category': 'factual', 'ideal': 'There is no cap on family size, age, or gender under PM-JAY.'},
    {'query': 'Can I use PM-JAY in a different state?', 'expanded': 'national portability PM-JAY different state treatment outside', 'gt_kw': ['portability', 'national', 'empaneled', 'anywhere'], 'category': 'process', 'ideal': 'Yes, national portability allows beneficiaries to seek treatment at any empaneled hospital across India.'},
    {'query': 'Are diagnostic tests covered under PM-JAY?', 'expanded': 'diagnostic tests lab pathology radiology covered PM-JAY package', 'gt_kw': ['diagnostic', 'tests', 'included', 'package'], 'category': 'factual', 'ideal': 'Yes, diagnostic tests are included within the comprehensive Health Benefit Packages.'},
    {'query': 'Is maternal care covered under PM-JAY?', 'expanded': 'maternal care delivery pregnancy covered PM-JAY package', 'gt_kw': ['maternal', 'delivery', 'pregnancy', 'package'], 'category': 'factual', 'ideal': 'Yes, maternal care including deliveries and newborn care are covered.'},
    {'query': 'What happens if a hospital charges extra money from a PM-JAY patient?', 'expanded': 'hospital charge extra money out of pocket grievance fraud penalty', 'gt_kw': ['grievance', 'fraud', 'penalty', 'de-empanelment'], 'category': 'process', 'ideal': 'Charging extra is a violation; the beneficiary can register a grievance leading to hospital penalties or de-empanelment.'},
    {'query': 'What is the Beneficiary Identification System (BIS)?', 'expanded': 'Beneficiary Identification System BIS verify identity software portal', 'gt_kw': ['BIS', 'verification', 'identity', 'software'], 'category': 'factual', 'ideal': 'BIS is the IT system used to verify beneficiary identity and issue Ayushman cards.'},
    {'query': 'What is the Transaction Management System (TMS)?', 'expanded': 'Transaction Management System TMS claim processing pre-authorization software', 'gt_kw': ['TMS', 'transaction', 'claim', 'software'], 'category': 'factual', 'ideal': 'TMS is the software used by hospitals for pre-authorization and claim submission.'},
    {'query': 'Are out-patient department (OPD) expenses covered?', 'expanded': 'OPD out patient department covered PM-JAY', 'gt_kw': ['OPD', 'not covered', 'hospitalization'], 'category': 'factual', 'ideal': 'No, PM-JAY primarily covers secondary and tertiary in-patient hospitalization, not general OPD.'},
    {'query': 'How many days of pre-hospitalization are covered?', 'expanded': 'pre-hospitalization days covered before admission PM-JAY', 'gt_kw': ['3 days', 'pre-hospitalization', 'diagnostics'], 'category': 'factual', 'ideal': 'PM-JAY covers 3 days of pre-hospitalization expenses, including diagnostics and medicines.'},
    {'query': 'How many days of post-hospitalization are covered?', 'expanded': 'post-hospitalization days covered after discharge PM-JAY', 'gt_kw': ['15 days', 'post-hospitalization', 'medicines'], 'category': 'factual', 'ideal': 'PM-JAY covers 15 days of post-hospitalization expenses like medicines and diagnostics.'},
    {'query': 'Who issues the Ayushman Card?', 'expanded': 'issue generate Ayushman card PMAM CSC operator', 'gt_kw': ['PMAM', 'CSC', 'SHA', 'approved'], 'category': 'process', 'ideal': 'Ayushman cards are generated by PMAMs or CSC operators after verification and SHA approval.'},
    {'query': 'Are food services provided to the patient?', 'expanded': 'food services dietary patient hospital PM-JAY', 'gt_kw': ['food', 'dietary', 'included', 'package'], 'category': 'factual', 'ideal': 'Yes, food services for the patient during the stay are included in the package rates.'},
    {'query': 'What is a Standard Treatment Guideline (STG)?', 'expanded': 'Standard Treatment Guideline STG medical protocol PM-JAY', 'gt_kw': ['STG', 'standard treatment guideline', 'protocol', 'quality'], 'category': 'factual', 'ideal': 'STGs are medical protocols that empaneled hospitals must follow to ensure quality of care.'},
    {'query': 'Can private hospitals participate in PM-JAY?', 'expanded': 'private hospital empanelment participate PM-JAY', 'gt_kw': ['private', 'empaneled', 'participate', 'criteria'], 'category': 'factual', 'ideal': 'Yes, private hospitals can participate by fulfilling empanelment criteria through the HEM portal.'},
    {'query': 'Is Aadhaar mandatory for PM-JAY?', 'expanded': 'Aadhaar mandatory compulsory beneficiary identification PM-JAY', 'gt_kw': ['Aadhaar', 'identification', 'preferred', 'alternate'], 'category': 'eligibility', 'ideal': 'Aadhaar is highly preferred for e-KYC, but alternate govt IDs can be used if Aadhaar is unavailable.'},
    {'query': 'What is the Hospital Empanelment Module (HEM)?', 'expanded': 'Hospital Empanelment Module HEM portal registration SHA', 'gt_kw': ['HEM', 'empanelment', 'portal', 'registration'], 'category': 'factual', 'ideal': 'HEM is the online portal where hospitals submit their applications for PM-JAY empanelment.'},
    {'query': 'How are package rates determined?', 'expanded': 'package rates determined pricing NHA committee PM-JAY', 'gt_kw': ['NHA', 'package rates', 'committee', 'revision'], 'category': 'factual', 'ideal': 'Package rates are determined by NHA expert committees and undergo periodic revisions.'},
    {'query': 'What happens if a treatment requires multiple packages?', 'expanded': 'multiple packages treatment surgical medical combination PM-JAY', 'gt_kw': ['multiple', 'packages', 'highest', 'discount'], 'category': 'process', 'ideal': 'For multiple surgical packages, the highest is paid at 100%, followed by 50% for the second, and 25% for subsequent ones.'},
    {'query': 'Who is a State Nodal Agency (SNA)?', 'expanded': 'State Nodal Agency SNA SHA implementation PM-JAY state', 'gt_kw': ['SNA', 'SHA', 'state', 'implementation'], 'category': 'factual', 'ideal': 'SNA (now mostly called SHA) is the apex body responsible for implementing PM-JAY at the state level.'},
    {'query': 'Are organ transplants covered under PM-JAY?', 'expanded': 'organ transplant covered PM-JAY package surgery', 'gt_kw': ['organ transplant', 'not generally', 'specific', 'state'], 'category': 'factual', 'ideal': 'Most major solid organ transplants are not covered under the standard PM-JAY national packages.'},
    {'query': 'What is the turnaround time for claim settlement?', 'expanded': 'TAT turnaround time claim settlement payment hospital PM-JAY', 'gt_kw': ['TAT', '15 days', 'settlement', 'payment'], 'category': 'process', 'ideal': 'The mandated turnaround time (TAT) for claim settlement is usually 15 days from submission.'},
    {'query': 'What is a Medical Audit?', 'expanded': 'medical audit desk field fraud detection PM-JAY', 'gt_kw': ['audit', 'medical', 'fraud', 'quality'], 'category': 'factual', 'ideal': 'A medical audit involves reviewing hospital records to ensure quality of care and prevent fraud/abuse.'},
    {'query': 'Can beneficiaries upgrade their ward by paying extra?', 'expanded': 'ward upgrade private room paying extra PM-JAY', 'gt_kw': ['upgrade', 'ward', 'not allowed', 'cashless'], 'category': 'process', 'ideal': 'No, beneficiaries cannot pay extra to upgrade wards; PM-JAY is strictly cashless for the specified package.'},
    {'query': 'What is a Claim Processing Agency (CPA)?', 'expanded': 'Claim Processing Agency CPA adjudication ISA PM-JAY', 'gt_kw': ['CPA', 'claim processing', 'adjudication', 'agency'], 'category': 'factual', 'ideal': 'A CPA is an agency engaged to process and adjudicate medical claims submitted by hospitals.'},
    {'query': 'What is the National Health Authority (NHA)?', 'expanded': 'National Health Authority NHA apex body implement PM-JAY', 'gt_kw': ['NHA', 'apex body', 'implement', 'national'], 'category': 'factual', 'ideal': "NHA is the apex body responsible for implementing India's flagship public health insurance scheme, PM-JAY."},
    {'query': 'Is there a premium to be paid by the beneficiary?', 'expanded': 'premium payment beneficiary cost PM-JAY', 'gt_kw': ['premium', 'free', 'no cost', 'fully funded'], 'category': 'factual', 'ideal': 'No, PM-JAY is a fully publicly funded scheme and beneficiaries do not pay any premium.'},
    {'query': 'What are unspecified packages?', 'expanded': 'unspecified package medical surgical approval PM-JAY', 'gt_kw': ['unspecified', 'approval', 'exceptional', 'pre-authorization'], 'category': 'process', 'ideal': 'Unspecified packages are for required treatments not listed in the standard HBP, requiring special approval.'},
    {'query': 'How is the scheme funded?', 'expanded': 'funding scheme centre state ratio PM-JAY', 'gt_kw': ['funding', 'centre', 'state', 'ratio'], 'category': 'factual', 'ideal': 'The scheme is centrally sponsored, with funding shared between the Centre and States (e.g., 60:40 or 90:10).'},
    {'query': 'What is the role of the District Implementation Unit (DIU)?', 'expanded': 'District Implementation Unit DIU role PM-JAY district', 'gt_kw': ['DIU', 'district', 'implementation', 'monitor'], 'category': 'factual', 'ideal': 'DIUs monitor and coordinate PM-JAY operations, empanelment, and grievance redressal at the district level.'},
    {'query': 'Are travel expenses to the hospital covered?', 'expanded': 'travel transport ambulance expenses covered PM-JAY', 'gt_kw': ['travel', 'transport', 'not covered', 'except'], 'category': 'factual', 'ideal': 'General travel expenses are not covered, but some specific packages may include limited transport allowances.'},
    {'query': 'What happens in case of a medical emergency?', 'expanded': 'medical emergency admission pre-authorization PM-JAY', 'gt_kw': ['emergency', 'admission', 'pre-authorization later', 'immediate'], 'category': 'process', 'ideal': 'In emergencies, hospitals must admit and treat immediately; pre-authorization can be obtained post-admission.'},
    {'query': 'Can an empaneled hospital deny treatment?', 'expanded': 'empaneled hospital deny refuse treatment beneficiary PM-JAY', 'gt_kw': ['deny', 'refuse', 'not allowed', 'grievance'], 'category': 'process', 'ideal': 'Empaneled hospitals cannot deny treatment for covered packages without valid medical reasons.'},
    {'query': 'What is an Insurance Support Agency (ISA)?', 'expanded': 'Insurance Support Agency ISA trust model PM-JAY', 'gt_kw': ['ISA', 'trust model', 'support', 'adjudication'], 'category': 'factual', 'ideal': 'In a Trust model, an ISA may be hired to manage claim adjudication and network management for the state.'},
    {'query': 'Are newborn babies automatically covered?', 'expanded': 'newborn baby infant automatically covered PM-JAY', 'gt_kw': ['newborn', 'automatically', 'covered', 'mother'], 'category': 'eligibility', 'ideal': "Yes, newborns are automatically covered under their mother's Ayushman card until they can be added to the family list."},
    {'query': 'How does PM-JAY ensure quality of care?', 'expanded': 'quality of care assurance NQAS NABH PM-JAY', 'gt_kw': ['quality', 'NABH', 'NQAS', 'guidelines', 'audit'], 'category': 'factual', 'ideal': 'Quality is ensured through standard treatment guidelines, medical audits, and incentives for NABH/NQAS certified hospitals.'},
]

# ── Metric helpers ────────────────────────────────────────────────────────────

def keyword_recall(context: str, gt_kw: list) -> float:
    ctx = context.lower()
    found = sum(1 for kw in gt_kw if kw.lower() in ctx)
    return round(found / len(gt_kw), 4) if gt_kw else 0.0


def context_precision(grades: list) -> float:
    if not grades: return 0.0
    return round(sum(1 for g in grades if g >= 1.0) / len(grades), 4)


def ndcg_at_k(grades: list, pool_grades: list, k: int = 4) -> float:
    """NDCG@k of the returned chunks, normalised by the best k chunks in the pool.

    The ideal ranking is drawn from the whole shared candidate pool, not just the
    chunks this configuration happened to return — otherwise any configuration
    that returns its own chunks in descending grade order scores 1.0 even when
    every one of those chunks is poor.
    """
    rel  = grades[:k]
    dcg  = sum(r / math.log2(i + 2) for i, r in enumerate(rel))
    idcg = sum(r / math.log2(i + 2)
               for i, r in enumerate(sorted(pool_grades, reverse=True)[:k]))
    return round(dcg / idcg, 4) if idcg > 0 else 0.0


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0: return 0.0
    return float(np.dot(a, b) / (na * nb))


ABS_FLOOR = 0.50   # absolute cosine floor below which a chunk is irrelevant (grade 0)


def grade_shared_pool(pool_texts: list, ideal_emb: np.ndarray, embedder) -> dict:
    """Grade a shared candidate pool 0-3 against the query's ideal answer.

    `pool_texts` is the union of every configuration's candidates for one query,
    so the percentile bins below are identical for all configurations and the
    resulting Context Precision / NDCG figures are directly comparable. The
    absolute floor prevents a uniformly poor pool from being graded on a curve.
    """
    if not pool_texts:
        return {}

    sims = [cosine_sim(np.array(embedder.embed_query(t[:500])), ideal_emb)
            for t in pool_texts]

    p75 = np.percentile(sims, 75)
    p50 = np.percentile(sims, 50)
    p25 = np.percentile(sims, 25)

    grades = {}
    for text, sim in zip(pool_texts, sims):
        if sim < ABS_FLOOR:
            grades[text] = 0.0
        elif sim >= p75:
            grades[text] = 3.0
        elif sim >= p50:
            grades[text] = 2.0
        elif sim >= p25:
            grades[text] = 1.0
        else:
            grades[text] = 0.0

    return grades


# ── Retrieval ─────────────────────────────────────────────────────────────────

_EVAL_RERANK_CAP   = 12   # max docs fed to reranker in eval (matches rag_pipeline)
_EVAL_RERANK_BATCH = 4    # forward-pass batch size (matches rag_pipeline)


def _batched_rerank(reranker, pairs: list) -> list:
    """Run reranker.predict in small batches to avoid OOM on CPU."""
    all_scores = []
    for start in range(0, len(pairs), _EVAL_RERANK_BATCH):
        batch = pairs[start : start + _EVAL_RERANK_BATCH]
        all_scores.extend(reranker.predict(batch))
        gc.collect()
    return all_scores


def retrieve(vs, search_query: str, original_query: str,
             use_reranking: bool, reranker, k: int = TOP_K_SEARCH, top_k_context: int = TOP_K_CONTEXT):
    results   = vs.similarity_search_with_score(search_query, k=k)
    filtered  = [(doc, s) for doc, s in results if s <= _SCORE_THRESHOLD]
    candidates = [doc for doc, _ in filtered]
    scores_raw = [s for _, s in filtered]

    # keyword fallback
    if len(candidates) < 3:
        kw_docs = keyword_search(original_query, vs, k=4)
        seen    = {d.page_content for d in candidates}
        extras  = [d for d in kw_docs if d.page_content not in seen]
        candidates += extras
        scores_raw += [_SCORE_THRESHOLD] * len(extras)

    if not candidates:
        return "", [], []

    if use_reranking:
        # Cap candidates before reranking to avoid OOM
        candidates = candidates[:_EVAL_RERANK_CAP]
        scores_raw = scores_raw[:_EVAL_RERANK_CAP]
        pairs   = [(original_query, d.page_content) for d in candidates]
        rscores = _batched_rerank(reranker, pairs)
        ranked  = sorted(zip(rscores, candidates, scores_raw),
                         key=lambda x: x[0], reverse=True)[:top_k_context]
        final_docs   = [d for _, d, _ in ranked]
    else:
        final_docs   = candidates[:top_k_context]

    context = "\n\n".join(d.page_content for d in final_docs)
    return context, candidates, final_docs


def v2_rank(vs, query: str, reranker, k: int = TOP_K_SEARCH, expanded: str = None):
    """Upgraded pipeline up to ranking: BM25 + Semantic → RRF → cross-encoder rank.

    `expanded` optionally supplies the static query expansion for the dense half,
    mirroring rag_pipeline.retrieve_context where the dense side searches the
    expanded query while BM25 searches the raw one. Left None, this configuration
    runs without expansion.

    Split out from compression so that the tau and top-K sweeps, which differ only
    in what they do *after* ranking, can share one retrieval and one cross-encoder
    pass per query instead of repeating both ten times over.
    """
    search_q = f"Ayushman Bharat PM-JAY {expanded or query}"
    sem_results = vs.similarity_search_with_score(search_q, k=k)
    sem_filtered = [(doc, s) for doc, s in sem_results if s <= _SCORE_THRESHOLD]
    sem_docs = [doc for doc, _ in sem_filtered]

    bm25_docs = bm25_search(query, k=k)

    all_lists = [l for l in [sem_docs, bm25_docs] if l]
    candidates = reciprocal_rank_fusion(all_lists) if all_lists else []

    if len(candidates) < 3:
        existing = {d.page_content for d in candidates}
        kw_docs = keyword_search(query, vs, k=4)
        candidates += [d for d in kw_docs if d.page_content not in existing]

    if not candidates:
        return [], []

    # Cap candidates before reranking to avoid OOM (same as rag_pipeline)
    candidates = candidates[:_EVAL_RERANK_CAP]
    # Same scheme-name stripping the deployed pipeline applies, so the
    # benchmark measures the retrieval that actually ships.
    _rq = _rp.rerank_query(query)
    pairs   = [(_rq, d.page_content) for d in candidates]
    rscores = _batched_rerank(reranker, pairs)
    ranked  = [d for _, d in sorted(zip(rscores, candidates),
                                    key=lambda x: x[0], reverse=True)]
    return candidates, ranked


def v2_compress(query: str, ranked: list, tau: float, top_k_context: int):
    """Take the top-K of a ranked list and apply local cosine compression at tau."""
    final_docs = ranked[:top_k_context]
    if not final_docs:
        return "", []

    em = _rp._embeddings_model
    if em is not None:
        raw_chunks = [d.page_content for d in final_docs]
        context = compress_context_local(query, raw_chunks, em, threshold=tau)
    else:
        context = "\n\n".join(d.page_content for d in final_docs)

    return context, final_docs


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("PM-JAY RAG Evaluation")
    print("=" * 60)

    print("\n[1/3] Loading vector store...")
    vs = create_vector_store()

    print("[2/3] Loading reranker...")
    reranker = get_reranker()

    # Reuse the embedding model singleton already loaded by create_vector_store().
    # Calling get_embeddings() again would allocate a second ~420 MB model
    # and exhaust the Windows paging file (OSError 1455).
    print("[3/3] Reusing embedding model singleton (already in memory)...")
    embedder = _rp._embeddings_model
    if embedder is None:
        raise RuntimeError(
            "[eval_metrics] _embeddings_model is None after create_vector_store(). "
            "This should never happen."
        )

    configs = [
        # name,                      mode,     use_exp, use_rerank, tau,  top_k
        ("Full System",              "legacy", True,    True,       None, TOP_K_CONTEXT),
        ("w/o Expansion",            "legacy", False,   True,       None, TOP_K_CONTEXT),
        ("w/o Reranking",            "legacy", True,    False,      None, TOP_K_CONTEXT),
        ("Baseline",                 "legacy", False,   False,      None, TOP_K_CONTEXT),
        ("Upgraded (tau=0.20)",      "v2",     False,   True,       0.20, TOP_K_CONTEXT),
        ("Upgraded (tau=0.25)",      "v2",     False,   True,       0.25, TOP_K_CONTEXT),
        ("Upgraded (tau=0.30)",      "v2",     False,   True,       0.30, TOP_K_CONTEXT),
        ("Upgraded (tau=0.35)",      "v2",     False,   True,       0.35, TOP_K_CONTEXT),
        ("Upgraded (tau=0.40)",      "v2",     False,   True,       0.40, TOP_K_CONTEXT),
        ("Upgraded (topK=2)",        "v2",     False,   True,       0.30, 2),
        ("Upgraded (topK=4)",        "v2",     False,   True,       0.30, 4),
        ("Upgraded (topK=6)",        "v2",     False,   True,       0.30, 6),
        ("Upgraded (topK=8)",        "v2",     False,   True,       0.30, 8),
        # Expansion-matched variant: isolates BM25+RRF+compression from expansion,
        # since "Full System" gets the static expansion and plain "Upgraded" does not.
        ("Upgraded +exp (tau=0.30)", "v2",     True,    True,       0.30, TOP_K_CONTEXT),
    ]

    # per-config accumulators
    contexts = {n[0]: [] for n in configs}
    agg = {n: {"ctx_prec": [], "kw_recall": [], "ndcg": [],
               "ans_rel": [], "faithful": []} for n, *_ in configs}

    print(f"\nRunning {len(TEST_SET)} queries × {len(configs)} configs...\n")

    for qi, test in enumerate(TEST_SET):
        q_orig = test["query"]
        q_exp  = f"Ayushman Bharat PM-JAY {test['expanded']}"
        q_raw  = f"Ayushman Bharat PM-JAY {q_orig}"

        # embed query and ideal answer once
        q_emb     = np.array(embedder.embed_query(q_orig))
        ideal_emb = np.array(embedder.embed_query(test["ideal"]))

        print(f"  [{qi+1:02d}/{len(TEST_SET)}] {q_orig[:65]}")

        # ── Pass 1: run every configuration, keeping its pool and its output ──
        # The tau and top-K sweeps differ only in post-ranking treatment, so the
        # retrieval and cross-encoder pass are computed once per expansion setting
        # and shared — ten v2 configurations cost two rank passes, not ten.
        runs = {}
        v2_ranked = {}
        for cfg_name, mode, use_exp, use_rerank, tau, k in configs:
            if mode == "v2":
                if use_exp not in v2_ranked:
                    v2_ranked[use_exp] = v2_rank(
                        vs, q_orig, reranker,
                        expanded=test["expanded"] if use_exp else None)
                candidates, ranked = v2_ranked[use_exp]
                ctx, docs = v2_compress(q_orig, ranked, tau, k)
            else:
                search_q = q_exp if use_exp else q_raw
                ctx, candidates, docs = retrieve(
                    vs, search_q, q_orig, use_rerank, reranker, top_k_context=k)
            runs[cfg_name] = (ctx, candidates, docs)

        # ── Pass 2: grade the union of all pools ONCE, shared by all configs ──
        pool_texts, seen = [], set()
        for _, candidates, _ in runs.values():
            for d in candidates:
                if d.page_content not in seen:
                    seen.add(d.page_content)
                    pool_texts.append(d.page_content)
        grades_dict = grade_shared_pool(pool_texts, ideal_emb, embedder)
        pool_grades = list(grades_dict.values())

        # ── Pass 3: score each configuration against those shared grades ─────
        for cfg_name, mode, use_exp, use_rerank, tau, k in configs:
            ctx, candidates, docs = runs[cfg_name]

            if not ctx.strip():
                for metric in agg[cfg_name]:
                    agg[cfg_name][metric].append(0.0)
                continue

            doc_grades = [grades_dict.get(d.page_content, 0.0) for d in docs]

            cp  = context_precision(doc_grades)
            kr  = keyword_recall(ctx, test["gt_kw"])
            nd  = ndcg_at_k(doc_grades, pool_grades, k=k)

            # Context Relevance / Alignment embed the POST-compression string, so
            # the tau ablation reflects what the LLM actually receives.
            ctx_emb = np.array(embedder.embed_query(ctx[:2000]))
            ar = round(max(0.0, cosine_sim(q_emb, ctx_emb)), 4)
            fp = round(max(0.0, cosine_sim(ideal_emb, ctx_emb)), 4)

            # The assembled context is saved verbatim, not just its scores.
            # Context Relevance and Alignment are cosines from the SAME encoder
            # that performed retrieval, so they cannot by themselves rule out
            # that the pipeline is being credited for optimising the quantity it
            # is graded on. Re-grading with an independent encoder settles that,
            # and keeping the contexts means doing so never requires re-running
            # this benchmark. Contexts are data, exactly as the labels are.
            contexts[cfg_name].append(ctx)

            agg[cfg_name]["ctx_prec"].append(cp)
            agg[cfg_name]["kw_recall"].append(kr)
            agg[cfg_name]["ndcg"].append(nd)
            agg[cfg_name]["ans_rel"].append(ar)
            agg[cfg_name]["faithful"].append(fp)

    # ── Print results ──────────────────────────────────────────────────────────
    print("\n" + "=" * 90)
    print(f"{'Configuration':<26} {'Ctx Prec':>14} {'KW Recall':>14} {'NDCG@4':>12} {'Ans Rel':>14} {'Faithful':>14}")
    print("-" * 90)

    summary = {}
    for cfg_name, *_ in configs:
        a = agg[cfg_name]
        cp  = round(np.mean(a["ctx_prec"]),  4);  cp_s  = round(np.std(a["ctx_prec"]),  4)
        kr  = round(np.mean(a["kw_recall"]), 4);  kr_s  = round(np.std(a["kw_recall"]), 4)
        nd  = round(np.mean(a["ndcg"]),      4);  nd_s  = round(np.std(a["ndcg"]),      4)
        ar  = round(np.mean(a["ans_rel"]),   4);  ar_s  = round(np.std(a["ans_rel"]),   4)
        fp  = round(np.mean(a["faithful"]),  4);  fp_s  = round(np.std(a["faithful"]),  4)
        summary[cfg_name] = {
            "Context Precision": cp, "Context Precision Std": cp_s,
            "Keyword Recall":    kr, "Keyword Recall Std":    kr_s,
            "NDCG@4":           nd, "NDCG@4 Std":           nd_s,
            "Answer Relevance":  ar, "Answer Relevance Std":  ar_s,
            "Faithfulness":      fp, "Faithfulness Std":      fp_s,
        }
        tag = " <<< NEW" if "Upgraded" in cfg_name else ""
        print(f"{cfg_name:<26} {cp:.4f}+/-{cp_s:.4f} {kr:.4f}+/-{kr_s:.4f} {nd:.4f}+/-{nd_s:.4f} {ar:.4f}+/-{ar_s:.4f} {fp:.4f}+/-{fp_s:.4f}{tag}")

    # ── Delta table: Upgraded vs Full System ───────────────────────────────────
    print("\n" + "=" * 80)
    print("Delta: Upgraded (tau=0.30)  vs  Full System")
    print("-" * 80)
    old = summary["Full System"]
    new = summary["Upgraded (tau=0.30)"]
    metrics = ["Context Precision", "Keyword Recall", "NDCG@4", "Answer Relevance", "Faithfulness"]
    print(f"  {'Metric':<22} {'Before':>8}  {'After':>8}  {'Delta':>8}  {'Change':>8}")
    print("  " + "-" * 56)
    for m in metrics:
        before = old[m]
        after  = new[m]
        delta  = after - before
        pct    = (delta / before * 100) if before > 0 else 0
        arrow  = "^" if delta > 0 else ("v" if delta < 0 else "=")
        print(f"  {m:<22} {before:>8.4f}  {after:>8.4f}  {delta:>+8.4f}  {arrow} {abs(pct):>5.1f}%")
    print("=" * 80)

    # ── Significance tests (paired t-tests vs Full System) ────────────────────
    # Bonferroni threshold for the two metrics tested simultaneously per comparison.
    BONFERRONI = 0.05 / 2
    n = len(TEST_SET)
    significance = {}
    print("\n" + "=" * 80)
    print(f"Significance Tests (paired t-test vs Full System, n={n})")
    print(f"alpha=0.05; Bonferroni-corrected alpha={BONFERRONI:.3f} for 2 metrics")
    print("-" * 80)
    for label, cfg in (("Proposed", "Upgraded (tau=0.30)"),
                       ("Proposed +exp", "Upgraded +exp (tau=0.30)")):
        t_ar, p_ar = scipy_stats.ttest_rel(agg[cfg]["ans_rel"],  agg["Full System"]["ans_rel"])
        t_fp, p_fp = scipy_stats.ttest_rel(agg[cfg]["faithful"], agg["Full System"]["faithful"])
        significance[cfg] = {
            "context_relevance": {"t": round(float(t_ar), 4), "p": float(p_ar)},
            "alignment":         {"t": round(float(t_fp), 4), "p": float(p_fp)},
        }
        print(f"  [{label} vs Full System]")
        for mname, t, p in (("Context Relevance", t_ar, p_ar), ("Alignment", t_fp, p_fp)):
            if p < BONFERRONI:
                verdict = "SIGNIFICANT (survives Bonferroni)"
            elif p < 0.05:
                verdict = "nominally significant only"
            else:
                verdict = "not significant"
            print(f"    {mname:<18}: t={t:+.4f}  p={p:.6f}  [{verdict}]")
    print("=" * 80)

    # ── Tau ablation (all 5 metrics) ─────────────────────────────────────────
    TAU_CFGS = [n for n in summary if "Upgraded" in n]
    if TAU_CFGS:
        print("\n" + "=" * 80)
        print(f"{'Tau':<22} {'Ctx Prec':>10} {'KW Recall':>10} {'NDCG@4':>8} {'Ans Rel':>10} {'Faithful':>10}")
        print("-" * 80)
        for n in TAU_CFGS:
            s = summary[n]
            tau_label = n.replace("Upgraded (", "").replace(")", "")
            print(f"  {tau_label:<20} {s['Context Precision']:>10.4f} {s['Keyword Recall']:>10.4f} {s['NDCG@4']:>8.4f} {s['Answer Relevance']:>10.4f} {s['Faithfulness']:>10.4f}")
        print("=" * 80)

    out = {"summary": summary, "per_query_raw": agg,
           "grading_encoder": "sentence-transformers/all-mpnet-base-v2",
           "contexts": contexts,
           "test_queries": [t["query"] for t in TEST_SET],
           "significance": significance}
    with open(result("eval_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nDetailed results saved -> eval_results.json")


if __name__ == "__main__":
    main()
