"""
project_paths.py
================
Canonical locations for this repository, resolved from the location of *this
file* rather than from the working directory.

Every script here is meant to be run directly --- ``python evaluation/eval_metrics.py``
--- from wherever the user happens to be. Relative paths such as
``"eval_results.json"`` therefore break the moment the caller's working
directory is not the repository root, which it usually is not once the tree has
directories in it. Resolving from ``__file__`` removes the whole class of
problem, and means the same command works from the repo root, from inside
``evaluation/``, or from an IDE with its own idea of the working directory.

Scripts bootstrap with::

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from project_paths import bootstrap, result
    bootstrap()

after which ``rag_pipeline`` and the other evaluation modules are importable and
``result("eval_results.json")`` names a file in ``results/``.
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

SRC = os.path.join(ROOT, "src")
EVALUATION = os.path.join(ROOT, "evaluation")
RESULTS = os.path.join(ROOT, "results")
TESTS = os.path.join(ROOT, "tests")

# Inputs and build products that are deliberately not tracked: the PDFs are too
# large for the repository and the index is rebuildable from them.
DATA = os.path.join(ROOT, "data")
CHROMA = os.path.join(ROOT, "chroma_db")


def bootstrap() -> None:
    """Put src/ and evaluation/ on the import path.

    Both are needed together more often than not: the evaluation scripts import
    ``rag_pipeline`` from src/, and the tests import both the pipeline and the
    analysis modules.
    """
    for directory in (SRC, EVALUATION):
        if directory not in sys.path:
            sys.path.insert(0, directory)


def result(name: str) -> str:
    """Absolute path to a file in results/, created if the directory is absent."""
    os.makedirs(RESULTS, exist_ok=True)
    return os.path.join(RESULTS, name)
