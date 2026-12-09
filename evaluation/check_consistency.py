"""
check_consistency.py
====================
Verifies that every figure quoted in README.md, report.tex and
ENGINEERING_LOG.md matches the JSON in results/ that produced it.

WHY THIS EXISTS
---------------
Each re-run of the benchmark changes numbers that appear in three prose
documents, several LaTeX tables and two plots. Updating them by hand is
reliable right up until it is not: a figure corrected in the README and missed
in the report is invisible until a reader checks, and the whole argument of
this project is that unchecked numbers are how claims go wrong.

Two audits during development found stale test counts in all three documents, a
defect count matching nothing, a benchmark output that had not been regenerated
after the retrieval changed, and a Markdown table silently split into three by
stray blank lines. None of those were caught by tests, because none of them are
code.

The comparison is always document against *JSON*, never document against
document -- otherwise two files that agree with each other and disagree with the
data would pass.

    python evaluation/check_consistency.py          # exits non-zero on mismatch
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from project_paths import ROOT, result                                # noqa: E402
import io                                                             # noqa: E402
import json                                                           # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DOCS = ["README.md", "ENGINEERING_LOG.md", "report.tex"]
METRICS = ["Context Precision", "Keyword Recall", "NDCG@4",
           "Answer Relevance", "Faithfulness"]
ADOPTED = "Upgraded (tau=0.30)"

problems = []
checks = 0


def load(name):
    return json.load(io.open(result(name), encoding="utf-8"))


def read(doc):
    return io.open(os.path.join(ROOT, doc), encoding="utf-8", newline="").read()


def expect(label, needle, docs, why=""):
    """The needle must appear in each named document."""
    global checks
    for d in docs:
        checks += 1
        if needle not in read(d):
            problems.append("%-22s %-34s missing %r %s" % (d, label, needle, why))


def main():
    global checks
    sig = load("significance_tests.json")["contrasts"]
    ev = load("eval_results.json")["summary"]
    ho = load("heldout_validation.json")
    ig = load("independent_grading.json")["graders"]
    hum = load("human_labels.json")["labels"]
    llm = load("faithfulness_labels.json")["labels"]
    tex = read("report.tex")
    # Scope each ablation search to its own table: a bare "^2 &" also
    # matches the cross-encoder score table added later.
    import re as _re
    tau_blk = _re.search(r"tab:ablation_tau.*?bottomrule", tex, _re.S).group(0)
    k_blk   = _re.search(r"tab:ablation_k.*?bottomrule", tex, _re.S).group(0)

    print("=" * 74)
    print("CONSISTENCY: documents vs results/*.json")
    print("=" * 74)

    # ---- 1. every significance delta must appear in the report ----
    n = 0
    for cname, cdata in sig.items():
        for mname, r in cdata["metrics"].items():
            n += 1
            needle = "$%+.1f" % r["delta_pct"] + chr(92) + "%$"
            expect("sig " + mname, needle, ["report.tex"], "(%s)" % cname[:30])
    print("  significance deltas checked        : %d" % n)

    # ---- 2. headline figures must appear in all three documents ----
    hd = sig["Upgraded (tau=0.30) vs Full System"]["metrics"]["Context Relevance"]
    expect("headline delta", "%.1f" % hd["delta_pct"], DOCS)
    expect("headline p", "%.6f" % hd["p"], DOCS)
    expect("effect size", "%.2f" % hd["cohens_dz"], ["ENGINEERING_LOG.md", "report.tex"])
    print("  headline delta / p / effect size   : checked in %d documents" % len(DOCS))

    # ---- 3. ablation tables must match the summary ----
    n = 0
    for tau in ("0.20", "0.25", "0.30", "0.35", "0.40"):
        cfg = "Upgraded (tau=%s)" % tau
        m = re.search(r"^%s & (.*?)\\\\" % re.escape(tau), tau_blk, re.M)
        if not m:
            problems.append("report.tex           tau row %s not found" % tau); continue
        got = [round(float(x), 4) for x in re.findall(r"\d\.\d{3,4}", m.group(1))]
        exp = [round(ev[cfg][c], 4) for c in METRICS]
        n += 1; checks += 1
        if got != exp:
            problems.append("report.tex           tau=%s row %s != json %s" % (tau, got, exp))
    for k in ("2", "4", "6", "8"):
        cfg = "Upgraded (topK=%s)" % k
        m = re.search(r"^%s & (.*?)\\\\" % k, k_blk, re.M)
        if not m:
            problems.append("report.tex           topK row %s not found" % k); continue
        got = [round(float(x), 4) for x in re.findall(r"\d\.\d{3,4}", m.group(1))]
        exp = [round(ev[cfg][c], 4) for c in METRICS]
        n += 1; checks += 1
        if got != exp:
            problems.append("report.tex           K=%s row %s != json %s" % (k, got, exp))
    print("  ablation table rows                : %d" % n)

    # ---- 4. held-out and independent graders ----
    expect("held-out delta",
           "%.1f" % ho["heldout"]["Context Relevance"]["delta_pct"], DOCS)
    sel = ho["selection"]["tau_crossover"]["selected"]
    expect("selected tau", sel.split("=")[-1].rstrip(")"), DOCS,
           "(the dev-selected value must be stated, not the adopted one)")
    for g in ig:
        d = ig[g]["contrasts"]["Upgraded (tau=0.30) vs Full System"]["Context Relevance"]
        expect("grader " + g, "%.1f" % d["delta_pct"], ["ENGINEERING_LOG.md", "report.tex"])
    print("  held-out + independent graders     : checked")

    # ---- 5. inter-annotator confusion matrix ----
    mat = {a: {b: 0 for b in "YPN"} for a in "YPN"}
    for arm in hum:
        for q, e in hum[arm].items():
            mat[e["label"]][llm[arm][q]["label"]] += 1
    for row in "YPN":
        v = mat[row]
        cells = r"\s*&\s*(?:\\textbf\{)?%d\}?" * 3 % (v["Y"], v["P"], v["N"])
        checks += 1
        if not re.search(r"Human %s" % row + cells, tex):
            problems.append("report.tex           confusion row Human %s != %s"
                            % (row, [v["Y"], v["P"], v["N"]]))
    print("  inter-annotator confusion matrix   : checked")

    # ---- 6. counts that drift ----
    n_tests = len(re.findall(r"^PASS", os.popen(
        '"%s" "%s"' % (sys.executable, os.path.join(ROOT, "tests", "test_pipeline.py"))
    ).read(), re.M))
    if n_tests:
        for d in DOCS:
            checks += 1
            body = read(d)
            stale = [m for m in re.findall(r"(\d+)\s+(?:regression tests|assertions|tests\))", body)
                     if int(m) != n_tests]
            if stale:
                problems.append("%-22s stale test count %s (actual %d)" % (d, stale, n_tests))
        print("  test count (%d) across documents    : checked" % n_tests)

    print()
    print("=" * 74)
    if problems:
        print("FAILED: %d problem(s) across %d checks" % (len(problems), checks))
        for p in problems:
            print("  ! " + p)
        sys.exit(1)
    print("CONSISTENT: all %d checks pass" % checks)


if __name__ == "__main__":
    main()
