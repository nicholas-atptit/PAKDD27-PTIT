"""Phase 1 evidence audit for the 34-event PAKDD 2027 final cohort.

READ-ONLY against the sealed empirical release. Writes only into
PAKDD2027_AUDIT_20261112/.

Produces:
  final_34_events_audit.xlsx
  source_inventory.csv
  source_provenance.md
  environment_manifest.md
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(r"K:\VSEF NEW PAPER")
REL = REPO / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUDIT = REPO / "PAKDD2027_AUDIT_20261112"
MS = AUDIT / "source_inventory" / "manuscript_source" / "PAKDD2027_LAB_FINAL_SOURCE"

CONDITION = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
ENGINE = "E4_SOURCE_SUPPORTED_REMEDIATION"

# Image-only documents that this audit independently re-rendered from the shipped
# PDF and read visually. The release ships no page rasters (evidence/pages/<sha>/
# is absent), so these verifications are out-of-band and must be labelled as such.
RERENDERED_VERIFIED = {
    "P2A32VN-11251fc8a89b44f4c23b7950": (
        "re-rendered p1 this audit: PV Drilling extraordinary disclosure dated "
        "18 Jan 2024, tax penalty Decision 2156/QD-XPHC dated 29 Dec 2023; "
        "matches registry event type and focal entity"),
    "P2A32VN-a775f9347001b3244a121e76": (
        "re-rendered p1 this audit: SABECO notice 802/TB-BSG dated 23 Oct 2024, "
        "public tender offer for Saigon Binh Tay Beer Group (SBB); matches "
        "registry ISSUER_AS_ACQUIRER / TARGET_ORDINARY_SHARES"),
}

STAMP = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load():
    outcomes = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    cohort = outcomes[outcomes["condition"] == CONDITION].copy()
    registry = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", low_memory=False)
    registry = registry.drop_duplicates("event_id", keep="first").set_index("event_id")
    lineage = pd.read_csv(REL / "SOURCE_TO_EVENT_LINEAGE.csv")
    lineage = lineage.drop_duplicates("event_id", keep="first").set_index("event_id")
    paths = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
    paths = paths[paths["condition"] == ENGINE]
    pageidx = pd.read_csv(REL / "evidence" / "DOCUMENT_PAGE_RENDER_INDEX.csv")
    docman = pd.read_csv(REL / "evidence" / "DOCUMENT_MANIFEST.csv")
    baseline = pd.read_csv(REL / "BASELINE_VS_FINAL.csv").set_index("condition")
    matched = pd.read_csv(REL / "MATCHED_EVENT_COMPARISON.csv")
    common = pd.read_csv(REL / "COMMON_SUPPORT_ANALYSIS.csv")
    severity = pd.read_csv(REL / "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv")
    return dict(cohort=cohort, registry=registry, lineage=lineage, paths=paths,
                pageidx=pageidx, docman=docman, baseline=baseline, matched=matched,
                common=common, severity=severity, outcomes=outcomes)


def real_text_chars(sha: str) -> int:
    p = REL / "evidence" / "text" / f"{sha}.txt"
    if not p.is_file():
        return -1
    t = p.read_text(encoding="utf-8", errors="replace")
    return len(re.sub(r"=== PAGE \d+ ===", "", t).strip())


def page_images_present(sha: str) -> int:
    d = REL / "evidence" / "pages" / sha
    if not d.is_dir():
        return 0
    return len([f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png"))])


STOP = set(
    "the and for with from that this which company limited public stock exchange notification "
    "announcement regarding shares share thong bao cong ty about other than into upon plan of".split()
)


def headline_overlap(headline: str, text: str) -> tuple[int, int, str]:
    toks = [w for w in re.findall(r"[a-zà-ỹ]{5,}", str(headline).lower()) if w not in STOP]
    if not toks:
        return 0, 0, ""
    low = text.lower()
    hits = [w for w in toks if w in low]
    miss = [w for w in toks if w not in low]
    return len(hits), len(toks), ";".join(miss[:6])


def verify_event(row, D) -> dict:
    eid = row["event_id"]
    reg = D["registry"].loc[eid] if eid in D["registry"].index else None
    lin = D["lineage"].loc[eid] if eid in D["lineage"].index else None

    rec = {
        "event_id": eid,
        "market": row["market"],
        "ticker": row["ticker"],
        "security_id": row["security_id"],
        "event_family_pipeline": row["family"],
        "evidence_tier": row["evidence_tier"],
        "first_post_event_date": row["first_date"],
        "last_post_event_date": row["last_date"],
        "effective_session": row["effective_session"],
        "reference_date": row["reference_date"],
        "reference_price": row["reference_price"],
        "observation_count": int(row["c_full"]),
        "t_bottom": int(row["t_bottom"]),
        "duration": int(row["duration"]),
        "recovered": bool(row["recovered"]),
        "rec_obs": (None if pd.isna(row["rec_obs"]) else int(row["rec_obs"])),
        "mrl_full": float(row["mrl_full"]),
        "censor": ("" if pd.isna(row["censor"]) else str(row["censor"])),
        "next_event_boundary": ("" if pd.isna(row["boundary"]) else str(row["boundary"])),
        "boundary_event_id": ("" if pd.isna(row["boundary_event_id"]) else str(row["boundary_event_id"])),
        "underlying_event_id": row["underlying_event_id"],
        "analysis_episode_id": row["analysis_episode_id"],
    }

    # ---- registry fields -------------------------------------------------
    if reg is not None:
        rec.update({
            "registry_event_date": reg.get("event_date"),
            "registry_headline": reg.get("headline"),
            "registry_source": reg.get("source"),
            "registry_family": reg.get("family"),
            "registry_corrected_family": reg.get("corrected_family"),
            "underlying_event_validity": reg.get("underlying_event_validity"),
            "disclosure_role": reg.get("disclosure_role"),
            "focal_entity": reg.get("focal_entity"),
            "instrument": reg.get("event_instrument"),
            "realization_status": reg.get("realization_status"),
            "materiality_status": reg.get("materiality_status"),
            "reason_code": reg.get("reason_code"),
            "strict_source_confirmed": reg.get("strict_source_confirmed"),
            "source_qualifying_record": reg.get("source_qualifying_record"),
            "equity_outcome_eligibility": reg.get("equity_outcome_eligibility"),
            "outcome_eligible": reg.get("outcome_eligible"),
            "unresolved_dependencies": reg.get("unresolved_dependencies"),
            "packet_ids": reg.get("packet_ids"),
        })
    else:
        for k in ["registry_event_date", "registry_headline", "registry_source", "registry_family",
                  "registry_corrected_family", "underlying_event_validity", "disclosure_role",
                  "focal_entity", "instrument", "realization_status", "materiality_status",
                  "reason_code", "strict_source_confirmed", "source_qualifying_record",
                  "equity_outcome_eligibility", "outcome_eligible", "unresolved_dependencies",
                  "packet_ids"]:
            rec[k] = ""

    # ---- lineage / artifact availability ---------------------------------
    if lin is not None:
        doc_rel = str(lin["document_path"]).replace("\\", "/")
        doc_abs = REL / doc_rel
        exists = doc_abs.is_file()
        declared = str(lin["document_sha256"]).lower()
        actual = sha256(doc_abs) if exists else ""
        txt = real_text_chars(declared)
        rec.update({
            "has_lineage": True,
            "source_url": lin.get("source_url"),
            "document_path": doc_rel,
            "document_sha256_declared": declared,
            "document_sha256_actual": actual,
            "document_sha256_match": bool(exists and actual == declared),
            "document_bytes": (doc_abs.stat().st_size if exists else None),
            "source_publication_date": ("" if pd.isna(lin.get("source_publication_date")) else lin.get("source_publication_date")),
            "captured_at_utc": lin.get("captured_at_utc"),
            "lineage_origin": lin.get("origin"),
            "source_identity_check": lin.get("source_identity_check"),
            "exact_packet_original": lin.get("exact_packet_original"),
            "source_stage": lin.get("source_stage"),
            "implemented_role": lin.get("implemented_role"),
            "lineage_evidence_tier": lin.get("evidence_tier"),
            "lineage_pages": str(lin.get("pages")),
            "lineage_facts": lin.get("facts"),
            "text_layer_chars": txt,
            "text_layer_usable": txt > 200,
            "page_images_on_disk": page_images_present(declared),
        })
    else:
        rec.update({
            "has_lineage": False, "source_url": "", "document_path": "",
            "document_sha256_declared": "", "document_sha256_actual": "",
            "document_sha256_match": False, "document_bytes": None,
            "source_publication_date": "", "captured_at_utc": "", "lineage_origin": "",
            "source_identity_check": "", "exact_packet_original": "",
            "source_stage": "", "implemented_role": "", "lineage_evidence_tier": "",
            "lineage_pages": "", "lineage_facts": "",
            "text_layer_chars": -1, "text_layer_usable": False, "page_images_on_disk": 0,
        })

    # ---- independent recomputation from path observations ----------------
    g = D["paths"][D["paths"]["event_id"] == eid].sort_values("date")
    if len(g):
        closes = g["analysis_close"].to_numpy(float)
        ref = float(g["reference_price"].iloc[0])
        rel = closes / ref - 1.0
        hit = np.flatnonzero(closes >= ref)
        rec_recomp = int(hit[0]) + 1 if len(hit) else None
        rec.update({
            "recomputed_observation_count": len(closes),
            "recomputed_reference_price": ref,
            "recomputed_mrl_full": float(rel.min()),
            "recomputed_t_bottom": int(np.argmin(rel)) + 1,
            "recomputed_rec_obs": rec_recomp,
            "recompute_mrl_abs_diff": abs(float(rel.min()) - float(row["mrl_full"])),
            "recompute_ref_abs_diff": abs(ref - float(row["reference_price"])),
            "recompute_count_match": len(closes) == int(row["c_full"]),
            "recompute_tbottom_match": (int(np.argmin(rel)) + 1) == int(row["t_bottom"]),
        })
    else:
        rec.update({"recomputed_observation_count": 0, "recomputed_reference_price": None,
                    "recomputed_mrl_full": None, "recomputed_t_bottom": None,
                    "recomputed_rec_obs": None, "recompute_mrl_abs_diff": None,
                    "recompute_ref_abs_diff": None, "recompute_count_match": False,
                    "recompute_tbottom_match": False})

    # ---- look-ahead guard -------------------------------------------------
    rec["reference_precedes_event"] = bool(
        pd.to_datetime(row["reference_date"]) < pd.to_datetime(row["effective_session"]))
    rec["path_starts_after_event"] = bool(
        pd.to_datetime(row["first_date"]) > pd.to_datetime(row["effective_session"]))

    # ---- headline-to-artifact lexical overlap ----------------------------
    if rec["text_layer_usable"]:
        txt = (REL / "evidence" / "text" / f"{rec['document_sha256_declared']}.txt").read_text(
            encoding="utf-8", errors="replace")
        txt = re.sub(r"=== PAGE \d+ ===", "", txt)
        hits, tot, miss = headline_overlap(rec["registry_headline"], txt)
        rec.update({"headline_tokens": tot, "headline_tokens_found": hits,
                    "headline_overlap_ratio": round(hits / tot, 3) if tot else None,
                    "headline_tokens_missing": miss})
    else:
        rec.update({"headline_tokens": None, "headline_tokens_found": None,
                    "headline_overlap_ratio": None, "headline_tokens_missing": ""})

    # ---- evidence classification -----------------------------------------
    rec["evidence_class"] = classify(rec)
    rec["impact_class"], rec["impact_reason"] = impact(rec)

    # Documents re-rendered and read visually during this audit. The release
    # ships no page rasters, so these were verified out-of-band; record that
    # explicitly rather than leaving them indistinguishable from the ten
    # image-only documents nobody has looked at.
    if eid in RERENDERED_VERIFIED:
        rec["impact_class"] = "NO_IDENTIFIED_IMPACT"
        rec["impact_reason"] = RERENDERED_VERIFIED[eid]
        rec["evidence_class"] = rec["evidence_class"].replace(
            "_SOURCE_IMAGE_ONLY", "_SOURCE_RERENDERED_VERIFIED")
    return rec


def classify(r: dict) -> str:
    """Assign the audit evidence class. Order matters: never promote to a
    stronger class than the artifacts establish."""
    if not r["has_lineage"]:
        return "SOURCE_ARTIFACT_MISSING"
    if not r["document_sha256_match"]:
        return "SOURCE_ARTIFACT_UNREADABLE_OR_HASH_MISMATCH"
    if r["strict_source_confirmed"] is True or r["evidence_tier"] == "SOURCE_CONFIRMED":
        return "SOURCE_CONFIRMED"
    if r["underlying_event_validity"] == "UNRESOLVED":
        if r["text_layer_usable"]:
            return "RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_READABLE"
        return "RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY"
    if r["evidence_tier"] == "SOURCE_SUPPORTED_INTERPRETATION":
        if r["text_layer_usable"]:
            return "SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE"
        return "SOURCE_SUPPORTED_INTERPRETATION_SOURCE_IMAGE_ONLY"
    return "OTHER"


def impact(r: dict) -> tuple[str, str]:
    """Impact classification, evidence-bounded. Never asserts that a
    conclusion changes without a verified result establishing it."""
    reasons = []
    material = False
    possible = False

    if not r["has_lineage"]:
        reasons.append("no captured artifact and no exposure-register entry for this packet")
        material = True
    elif not r["document_sha256_match"]:
        reasons.append("declared artifact hash does not match bytes on disk")
        material = True
    elif not r["text_layer_usable"] and not r["page_images_on_disk"]:
        possible = True
        reasons.append("image-only scan; page raster not persisted in the release, "
                       "so document content cannot be re-verified without re-render")

    if r["underlying_event_validity"] == "UNRESOLVED":
        possible = True
        reasons.append("underlying event validity UNRESOLVED under the comparability policy")

    if r["headline_overlap_ratio"] is not None and r["headline_overlap_ratio"] < 0.5:
        possible = True
        reasons.append(f"registry headline lexical overlap with artifact only "
                       f"{r['headline_overlap_ratio']:.2f} ({r['headline_tokens_missing']})")

    if r["censor"] == "ADMINISTRATIVE_END":
        possible = True
        reasons.append("administratively censored: recovery/RMST not observed to horizon")

    if not reasons:
        return "NO_IDENTIFIED_IMPACT", "artifact verified; registry fields consistent with source"
    if material:
        return "POTENTIALLY_MATERIAL", "; ".join(reasons)
    if possible:
        return "POSSIBLY_RELEVANT", "; ".join(reasons)
    return "CANNOT_ASSESS", "; ".join(reasons)


def main() -> int:
    AUDIT.mkdir(exist_ok=True)
    (AUDIT / "source_inventory").mkdir(exist_ok=True)
    D = load()
    cohort = D["cohort"]
    assert len(cohort) == 34, f"cohort size {len(cohort)} != 34"
    assert cohort["event_id"].is_unique, "duplicate event ids in cohort"

    rows = [verify_event(r, D) for _, r in cohort.iterrows()]
    E = pd.DataFrame(rows)

    # ---------- source_inventory.csv --------------------------------------
    inv = []
    for name, rel in [
        ("final_cohort_outcomes", "FINAL_EVENT_LEVEL_OUTCOMES.csv"),
        ("final_event_registry", "FINAL_EVENT_REGISTRY.csv"),
        ("final_event_timeline", "FINAL_EVENT_TIMELINE.csv"),
        ("source_to_event_lineage", "SOURCE_TO_EVENT_LINEAGE.csv"),
        ("matched_event_comparison", "MATCHED_EVENT_COMPARISON.csv"),
        ("common_support_analysis", "COMMON_SUPPORT_ANALYSIS.csv"),
        ("baseline_vs_final", "BASELINE_VS_FINAL.csv"),
        ("qc_failure_mode_evidence", "QC_FAILURE_MODE_EVIDENCE.csv"),
        ("final_qc_ablations", "FINAL_QC_ABLATIONS.csv"),
        ("survival_support", "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv"),
        ("source_missing_exposure", "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv"),
        ("document_manifest", r"evidence\DOCUMENT_MANIFEST.csv"),
        ("document_page_render_index", r"evidence\DOCUMENT_PAGE_RENDER_INDEX.csv"),
        ("price_path_observations", r"outputs\E4_PRICE_PATH_OBSERVATIONS.parquet"),
        ("b0_reconstructed_paths", r"outputs\B0_RECONSTRUCTED_PATHS.parquet"),
        ("historical_path_check", r"outputs\HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv"),
        ("release_checksums", "SHA256SUMS.txt"),
        ("release_seal_receipt", "SEAL_VERIFICATION.json"),
        ("environment_manifest", "ENVIRONMENT_MANIFEST.json"),
        ("config_final_analysis", r"config\final_analysis_v1.json"),
        ("config_run", r"config\run_v1.json"),
    ]:
        p = REL / rel
        inv.append({
            "artifact": name,
            "path": str(p),
            "exists": p.is_file(),
            "bytes": (p.stat().st_size if p.is_file() else None),
            "sha256": (sha256(p) if p.is_file() else ""),
            "role": "authoritative" if name not in ("release_seal_receipt",) else "receipt",
        })
    for name, p in [
        ("manuscript_tex", MS / "main.tex"),
        ("manuscript_bib", MS / "references.bib"),
        ("manuscript_blind_pdf",
         REPO / "paper_outputs" / "PAKDD2027_LAB_COMPETITION_FINAL_20261103T001632Z" / "PAKDD2027_LAB_FINAL_BLIND.pdf"),
        ("verification_receipt",
         REPO / "paper_outputs" / "PAKDD2027_LAB_COMPETITION_FINAL_20261103T001632Z" / "FINAL_VERIFICATION_RECEIPT.md"),
        ("reconcile_script", MS / "verification" / "reconcile.py"),
        ("reconcile_output", MS / "verification" / "RECONCILIATION.csv"),
    ]:
        inv.append({
            "artifact": name, "path": str(p), "exists": p.is_file(),
            "bytes": (p.stat().st_size if p.is_file() else None),
            "sha256": (sha256(p) if p.is_file() else ""), "role": "manuscript",
        })
    pd.DataFrame(inv).to_csv(AUDIT / "source_inventory.csv", index=False)

    # ---------- sheet: all_34_events --------------------------------------
    all_cols = [
        "event_id", "market", "ticker", "security_id", "event_family_pipeline",
        "registry_family", "registry_corrected_family", "registry_event_date",
        "first_post_event_date", "effective_session", "reference_date", "reference_price",
        "observation_count", "t_bottom", "duration", "recovered", "rec_obs", "mrl_full",
        "censor", "next_event_boundary", "boundary_event_id", "underlying_event_id",
        "analysis_episode_id", "evidence_tier", "evidence_class", "impact_class",
    ]
    sheet1 = E[all_cols].copy()

    # ---------- sheet: source_evidence ------------------------------------
    src_cols = [
        "event_id", "market", "ticker", "registry_headline", "registry_source",
        "has_lineage", "source_url", "document_path", "document_sha256_declared",
        "document_sha256_actual", "document_sha256_match", "document_bytes",
        "source_publication_date", "captured_at_utc", "lineage_origin",
        "source_identity_check", "exact_packet_original", "source_stage",
        "implemented_role", "lineage_evidence_tier", "lineage_pages",
        "text_layer_chars", "text_layer_usable", "page_images_on_disk",
        "headline_tokens", "headline_tokens_found", "headline_overlap_ratio",
        "headline_tokens_missing", "lineage_facts", "packet_ids",
    ]
    sheet2 = E[src_cols].copy()

    # ---------- sheet: eligibility_review ----------------------------------
    el_cols = [
        "event_id", "market", "ticker", "underlying_event_validity", "disclosure_role",
        "focal_entity", "instrument", "realization_status", "materiality_status",
        "strict_source_confirmed", "source_qualifying_record", "equity_outcome_eligibility",
        "outcome_eligible", "reason_code", "unresolved_dependencies",
        "effective_session", "reference_date", "reference_precedes_event",
        "path_starts_after_event", "recomputed_observation_count",
        "recomputed_reference_price", "recomputed_mrl_full", "recomputed_t_bottom",
        "recompute_mrl_abs_diff", "recompute_ref_abs_diff", "recompute_count_match",
        "recompute_tbottom_match",
    ]
    sheet3 = E[el_cols].copy()

    # ---------- sheet: status_summary -------------------------------------
    total = len(E)
    n_class = E["evidence_class"].value_counts()
    n_impact = E["impact_class"].value_counts()

    def ncls(key: str) -> int:
        return int(n_class[key]) if key in n_class.index else 0

    n_rerendered = int(sum(int(v) for k, v in n_class.items()
                           if str(k).endswith("_SOURCE_RERENDERED_VERIFIED")))
    strict = int((E["strict_source_confirmed"] == True).sum())
    valid = int((E["underlying_event_validity"] == "VALID").sum())
    unres = int((E["underlying_event_validity"] == "UNRESOLVED").sum())
    has_lin = int(E["has_lineage"].sum())
    no_lin = total - has_lin
    readable = int(E["text_layer_usable"].sum())
    img_only = int(((~E["text_layer_usable"]) & E["has_lineage"]).sum())

    summary_rows = [
        ("TOTAL_OUTCOME_EVENTS", total, "FINAL_EVENT_LEVEL_OUTCOMES.csv, condition=" + CONDITION,
         "Denominator for every per-event rate below."),
        ("UNIQUE_EVENT_IDS", int(E["event_id"].nunique()), "same", "Event-ID uniqueness check."),
        ("UNIQUE_SECURITIES", int(E["security_id"].nunique()), "same", "27 as reported in manuscript."),
        ("MARKETS_REPRESENTED", int(E["market"].nunique()), "same", "Indonesia, Malaysia, Thailand, Vietnam."),
        ("SOURCE_CONFIRMED_STRICT", strict, "FINAL_EVENT_REGISTRY.csv strict_source_confirmed==True",
         "Subset of TOTAL. Only these are strictly source-confirmed outcomes."),
        ("SOURCE_SUPPORTED_INTERPRETATION", int((E["evidence_tier"] == "SOURCE_SUPPORTED_INTERPRETATION").sum()),
         "FINAL_EVENT_REGISTRY.csv evidence_tier",
         "Overlaps other categories; machine-assisted interpretation, NOT source confirmation."),
        ("UNDERLYING_EVENT_VALIDITY_VALID", valid, "FINAL_EVENT_REGISTRY.csv underlying_event_validity",
         "Validity axis only; independent of strict source confirmation."),
        ("UNDERLYING_EVENT_VALIDITY_UNRESOLVED", unres, "same",
         "Retained under the comparability policy, NOT source-confirmed."),
        ("OUTCOME_ELIGIBLE_TRUE", int((E["outcome_eligible"] == True).sum()), "FINAL_EVENT_REGISTRY.csv",
         "All 34 by construction of the exported cohort."),
        ("HAS_SOURCE_LINEAGE_ROW", has_lin, "SOURCE_TO_EVENT_LINEAGE.csv", "Denominator for artifact checks."),
        ("NO_SOURCE_LINEAGE_ROW", no_lin, "same, anti-join on event_id",
         "No captured artifact AND no exposure-register entry; audit blocker."),
        ("ARTIFACT_PRESENT_AND_HASH_MATCHED", int(E["document_sha256_match"].sum()),
         "recomputed SHA-256 vs DOCUMENT lineage",
         "Bytes on disk verified independently of the release manifest."),
        ("ARTIFACT_TEXT_LAYER_USABLE_GT200CHARS", readable, "evidence/text/*.txt after stripping page markers",
         "Enables direct lexical verification of the disclosure."),
        ("ARTIFACT_IMAGE_ONLY_NO_PERSISTED_RASTER", img_only, "evidence/pages/<sha>/ absent",
         "Content re-verifiable only by re-rendering the PDF; not covered by the release."),
        ("EVIDENCE_CLASS_SOURCE_CONFIRMED", ncls("SOURCE_CONFIRMED"), "this audit", "Audit annotation."),
        ("EVIDENCE_CLASS_SOURCE_SUPPORTED_READABLE",
         ncls("SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE"), "this audit", "Audit annotation."),
        ("EVIDENCE_CLASS_SOURCE_SUPPORTED_IMAGE_ONLY",
         ncls("SOURCE_SUPPORTED_INTERPRETATION_SOURCE_IMAGE_ONLY"), "this audit",
         "Image-only and still unread. Zero because both such documents were re-rendered."),
        ("EVIDENCE_CLASS_RETAINED_READABLE",
         ncls("RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_READABLE"),
         "this audit", "Audit annotation."),
        ("EVIDENCE_CLASS_RETAINED_IMAGE_ONLY",
         ncls("RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY"),
         "this audit", "Audit annotation."),
        ("EVIDENCE_CLASS_RERENDERED_AND_VERIFIED", n_rerendered, "this audit",
         "Image-only in the release, but re-rendered from the shipped PDF and read "
         "during this audit (PVD, SAB). Out-of-band verification, not covered by the seal."),
        ("EVIDENCE_CLASS_SOURCE_ARTIFACT_MISSING", ncls("SOURCE_ARTIFACT_MISSING"),
         "this audit", "Audit blocker."),
        ("IMPACT_POTENTIALLY_MATERIAL", int(n_impact.get("POTENTIALLY_MATERIAL", 0)), "this audit", ""),
        ("IMPACT_POSSIBLY_RELEVANT", int(n_impact.get("POSSIBLY_RELEVANT", 0)), "this audit", ""),
        ("IMPACT_NO_IDENTIFIED_IMPACT", int(n_impact.get("NO_IDENTIFIED_IMPACT", 0)), "this audit", ""),
        ("RECOMPUTE_MRL_ALL_WITHIN_1E12", bool((E["recompute_mrl_abs_diff"] < 1e-12).all()),
         "independent recomputation", "Event-level arithmetic reproduces from published paths."),
        ("RECOMPUTE_OBS_COUNT_ALL_MATCH", bool(E["recompute_count_match"].all()), "same", ""),
        ("RECOMPUTE_TBOTTOM_ALL_MATCH", bool(E["recompute_tbottom_match"].all()), "same", ""),
        ("LOOKAHEAD_REFERENCE_VIOLATIONS", int((~E["reference_precedes_event"]).sum()), "same",
         "Count of events whose reference date is not strictly before the effective session."),
        ("CENSORED_ADMINISTRATIVE_END", int((E["censor"] == "ADMINISTRATIVE_END").sum()), "cohort", ""),
    ]
    sheet4 = pd.DataFrame(summary_rows, columns=["metric", "value", "source_artifact", "definition_and_overlap"])

    # ---------- sheet: needs_follow_up ------------------------------------
    follow = E[(E["impact_class"] != "NO_IDENTIFIED_IMPACT") |
               (E["evidence_class"].str.startswith("SOURCE_ARTIFACT"))].copy()
    follow["required_action"] = [
        ("Obtain and capture the original disclosure document, then re-verify event type, "
         "focal entity, instrument and dates against the registry fields."
         if not h else
         ("Re-render the PDF pages and OCR/visually verify the disclosure against the registry fields."
          if not u else
          "Resolve the underlying-event validity; reconcile the registry headline with the artifact text."))
        for h, u in zip(follow["has_lineage"], follow["text_layer_usable"])
    ]
    f_cols = ["event_id", "market", "ticker", "evidence_class", "impact_class",
              "underlying_event_validity", "has_lineage", "text_layer_usable",
              "headline_overlap_ratio", "impact_reason", "required_action"]
    sheet5 = follow[f_cols].copy()

    # ---------- sheet: field_definitions ----------------------------------
    defs = [
        ("event_id", "Pipeline event identifier from the sealed release.", "FINAL_EVENT_LEVEL_OUTCOMES.csv"),
        ("evidence_class", "Audit annotation of evidence strength. Not a replacement for the pipeline label.", "this audit"),
        ("SOURCE_CONFIRMED", "strict_source_confirmed == True in FINAL_EVENT_REGISTRY.csv.", "registry"),
        ("SOURCE_SUPPORTED_INTERPRETATION", "Registry tier: machine-assisted reading of a captured document; not human-adjudicated.", "registry"),
        ("RETAINED_COMPARABILITY_POLICY_...", "Underlying validity UNRESOLVED but the event is retained for outcome measurement under the frozen policy.", "registry + policy"),
        ("SOURCE_ARTIFACT_MISSING", "No lineage row, no captured document, and no entry in SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv.", "this audit"),
        ("impact_class", "Bounded assessment of whether the uncertainty could affect a measurement or conclusion.", "this audit"),
        ("POTENTIALLY_MATERIAL", "A required artifact is absent or bytes do not match, so the claim rests on no reproducible evidence.", "this audit"),
        ("POSSIBLY_RELEVANT", "Evidence exists but is image-only, validity is unresolved, or headline/artifact overlap is low.", "this audit"),
        ("NO_IDENTIFIED_IMPACT", "Artifact verified and registry fields consistent with the source text.", "this audit"),
        ("reference_precedes_event", "Guard for look-ahead: reference_date must be strictly before effective_session.", "this audit"),
        ("recompute_mrl_abs_diff", "|independently recomputed MRL - published MRL| from E4_PRICE_PATH_OBSERVATIONS.parquet.", "this audit"),
        ("text_layer_usable", "Extracted text after stripping page markers exceeds 200 characters.", "evidence/text"),
        ("headline_overlap_ratio", "Share of distinctive registry-headline tokens (len>=5, stopwords removed) found in the artifact text.", "this audit"),
        ("mrl_full", "Maximum reference-relative loss over the retained post-event path; a proportion, not a percentage.", "vdq/estimands.py"),
        ("observation_count", "c_full: number of retained valid-clock observations in the post-event path.", "vdq/estimands.py"),
        ("censor", "ADMINISTRATIVE_END when the path ends at the data boundary without recovery; blank when recovered.", "e4_measure.py"),
    ]
    sheet6 = pd.DataFrame(defs, columns=["field", "definition", "provenance"])

    # ---------- workbook ---------------------------------------------------
    xlsx = AUDIT / "final_34_events_audit.xlsx"
    with pd.ExcelWriter(xlsx, engine="openpyxl") as xw:
        sheet1.to_excel(xw, sheet_name="all_34_events", index=False)
        sheet2.to_excel(xw, sheet_name="source_evidence", index=False)
        sheet3.to_excel(xw, sheet_name="eligibility_review", index=False)
        sheet4.to_excel(xw, sheet_name="status_summary", index=False)
        sheet5.to_excel(xw, sheet_name="needs_follow_up", index=False)
        sheet6.to_excel(xw, sheet_name="field_definitions", index=False)
    E.to_csv(AUDIT / "logs" / "event_audit_full.csv", index=False)

    payload = {
        "generated_utc": STAMP,
        "total": total,
        "n_class": n_class.to_dict(),
        "n_impact": n_impact.to_dict(),
        "strict": strict, "valid": valid, "unresolved": unres,
        "has_lineage": has_lin, "no_lineage": no_lin,
        "readable": readable, "image_only": img_only,
        "summary": sheet4.to_dict("records"),
        "follow_up": follow["event_id"].tolist(),
    }
    (AUDIT / "logs" / "phase1_summary.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ["total", "n_class", "n_impact", "strict", "valid",
                                              "unresolved", "has_lineage", "no_lineage",
                                              "readable", "image_only"]}, indent=2, default=str))
    print("\nfollow-up events:", len(follow))
    print(xlsx)
    return 0


if __name__ == "__main__":
    sys.exit(main())
