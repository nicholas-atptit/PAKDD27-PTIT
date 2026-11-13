"""Read-only access to the frozen release and source data (paths and checksums)."""
from __future__ import annotations

import hashlib
import os
from functools import lru_cache
from pathlib import Path

import pandas as pd

# Author-side root for the earlier pipeline generation this module reads.
#
# IMPORTANT: this module addresses release directories (paper2_final_submission,
# paper2_primary_shock_recovery_a32b, asean_event_recovery_v6_full_coverage) that are NOT
# redistributed with this repository, because they contain the licensed price series.
# The hardcoded K: path is therefore retained as the historical default, but it is now
# overridable so a reviewer can point it at their own entitled copy without editing code.
ROOT = Path(os.environ.get("PAKDD27_DATA_ROOT", r"K:/VSEF NEW PAPER"))
OUT_ROOT = ROOT / "paper_outputs"
REL = OUT_ROOT / "paper2_final_submission"
A32B = OUT_ROOT / "paper2_primary_shock_recovery_a32b"
A32D = OUT_ROOT / "paper2_rights_offering_price_integrity"
V6 = OUT_ROOT / "asean_event_recovery_v6_full_coverage"
PANEL = V6 / "FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet"
SCB_ID = "SEC-a6e2fb0f72c7ab6ba0a455e9"
SCB = V6 / "raw_acquisition" / "prices" / "yahoo_chart" / "Thailand" / f"{SCB_ID}.csv"
POPULATION = A32B / "AUDITED_A32B_PRIMARY_REGISTRY.csv"
VN_PROVENANCE = A32B / "P2_A32B_VN_330_PRIMARY_PROVENANCE.csv"
ENTRY_START, ENTRY_END = "2024-01-01", "2026-06-01"

INPUTS = {
    "frozen_primary_registry": REL / "P2_FINAL_PRIMARY_REGISTRY.csv",
    "frozen_technical_main": REL / "P2_FINAL_TECHNICAL_MAIN.csv",
    "frozen_price_integrity": REL / "P2_FINAL_PRICE_INTEGRITY_AUDIT.csv",
    "frozen_outcome_eligible_main": REL / "P2_FINAL_OUTCOME_ELIGIBLE_MAIN.csv",
    "frozen_outcome_eligible_strict": REL / "P2_FINAL_OUTCOME_ELIGIBLE_STRICT.csv",
    "frozen_event_outcomes": REL / "P2_FINAL_EVENT_LEVEL_OUTCOMES.csv",
    "frozen_main_results": REL / "P2_FINAL_MAIN_RESULTS.csv",
    "frozen_study_universe": REL / "P2_FINAL_STUDY_UNIVERSE.csv",
    "frozen_scope_census": REL / "P2_FINAL_ANALYSIS_SCOPE_CENSUS.csv",
    "disclosure_population": POPULATION,
    "vn_provenance": VN_PROVENANCE,
    "price_panel": PANEL,
    "scb_overlay": SCB,
    "rights_terms_audit": A32D / "P2_A32D_RIGHTS_TERMS_AUDIT.csv",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, low_memory=False)


def truthy(v) -> bool:
    return str(v).strip().lower() in {"true", "1", "yes"}


@lru_cache(maxsize=1)
def frozen() -> dict[str, pd.DataFrame]:
    return {k: read_csv(p) for k, p in INPUTS.items() if p.suffix == ".csv" and k.startswith("frozen")}


@lru_cache(maxsize=1)
def panel() -> pd.DataFrame:
    """Full-column frozen panel with the permitted SCB overlay (same substitution as the frozen code)."""
    p = pd.read_parquet(PANEL)
    s = pd.read_csv(SCB)
    ov = pd.DataFrame({
        "security_id": SCB_ID, "market": "Thailand", "ticker": "SCB", "date": pd.to_datetime(s["date"]),
        "analysis_close": pd.to_numeric(s["adj_close"]), "raw_close": pd.to_numeric(s["close"]),
        "raw_volume": pd.to_numeric(s["volume"]), "safe_for_recovery": True, "corporate_action_flag": False,
        "provider_splice_flag": False, "corporate_action_adjusted": True, "price_source": "YAHOO_SCB_OVERLAY",
    })
    p = pd.concat([p[p.security_id != SCB_ID], ov], ignore_index=True)
    p["date"] = pd.to_datetime(p["date"]).dt.normalize()
    return p.sort_values(["security_id", "date"], kind="mergesort").reset_index(drop=True)


@lru_cache(maxsize=1)
def population() -> pd.DataFrame:
    """All enumerated disclosures for the 196 analytical securities inside the entry window."""
    pop = read_csv(POPULATION)
    uni = set(frozen()["frozen_study_universe"].security_id)
    pop = pop[pop.security_id.isin(uni) & pop.event_date.between(ENTRY_START, ENTRY_END)].copy()
    return pop.reset_index(drop=True)


@lru_cache(maxsize=1)
def vn_bodies() -> dict[str, str]:
    v = read_csv(VN_PROVENANCE)
    return dict(zip(v.candidate_event_id, v.title_vi + " " + v.body_vi))


def input_checksums() -> pd.DataFrame:
    return pd.DataFrame([{"input": k, "path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)}
                         for k, p in INPUTS.items()])
