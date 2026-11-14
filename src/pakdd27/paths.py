"""Mount and layout resolution.

Everything is environment-driven so the same code runs from a container, from a
PowerShell session, and from CI. Absolute defaults are never required.
"""
from __future__ import annotations

import os
from pathlib import Path

# /app in the image, <repo> on a host checkout.
APP_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = APP_ROOT / "src"
PUBLIC_DATA = APP_ROOT / "data"
REPRO_DIR = APP_ROOT / "reproducibility"
CONFIG_DIR = APP_ROOT / "configs"

# Publication layout of the archived research packages, relative to the repository
# root. Both the expected-results builder (published copy) and the verifier's symlink
# farm (regenerated copy) resolve through these, so the two can never drift apart.
ARCHIVE_ROBUSTNESS = "archive/experiments/PAKDD27_ROBUSTNESS_20261113"
ARCHIVE_FINAL_EXPERIMENTS = "archive/experiments/PAKDD27_FINAL_EXPERIMENTS_20261114"


def _dir(env: str, container: str, fallback: str) -> Path:
    explicit = os.environ.get(env)
    if explicit:
        return Path(explicit).expanduser()
    if Path(container).exists():
        return Path(container)
    return APP_ROOT / fallback


DATA_ROOT = _dir("PAKDD_DATA_ROOT", "/research/data/restricted", "local-data")
WORK_ROOT = _dir("PAKDD_WORK_ROOT", "/research/work", "local-work")
OUT_ROOT = _dir("PAKDD_OUT_ROOT", "/research/outputs", "results")
LOG_ROOT = OUT_ROOT / "logs"

# Bundle-internal roles. A bundle is any directory laid out this way; the export
# script in scripts/export_restricted_bundle.py produces exactly this shape.
ROLES = {
    "release": "release",
    "repository": "repository",
    "source_ontology": "source_ontology",
    "human_release": "human_release",
    "historical": "historical",
    "e4_baseline": "e4_baseline",
}


def role(name: str) -> Path:
    return DATA_ROOT / ROLES[name]


def manifest_path() -> Path:
    return DATA_ROOT / "BUNDLE.json"


def expected_path() -> Path:
    return REPRO_DIR / "expected_results.json"


def rules_path() -> Path:
    return REPRO_DIR / "validation_rules.yaml"


def public_audit_ledger() -> Path:
    return PUBLIC_DATA / "public" / "audit" / "event_audit_full.csv"


def public_evidence_ledger() -> Path:
    return PUBLIC_DATA / "public" / "audit" / "event_evidence_ledger.csv"


REQUIRED_ROLES = ("release", "repository", "source_ontology", "historical", "e4_baseline")
OPTIONAL_ROLES = ("human_release",)
