"""Classify the complete PAKDD artifact set into publishable vs. withheld, and size it.

The earlier publication covered ONE release (PAKDD2027_EMPIRICAL_FINAL). The inventory shows
nine PAKDD release trees plus two audit workspaces, totalling ~1.7 GB with ~1.14 GB unique.
Most of that bulk is licensed price panels and third-party documents, which cannot be
redistributed. This script measures what is actually publishable so the decision is made on
numbers rather than assumption.

Usage: python classify_pakdd_corpus.py
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
OUT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "pakdd_corpus_classification.json"

# Trees that belong to the PAKDD 2027 paper (not sibling papers).
TREES = [
    "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z",
    "paper_outputs/PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734",
    "paper_outputs/PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436",
    "paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910",
    "paper_outputs/PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z",
    "paper_outputs/PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752",
    "paper_outputs/asean_event_recovery_v6_full_coverage",
    "paper_outputs/asean_event_recovery_v7_census_closure",
    "paper_outputs/asean_event_recovery_v9_integrity_recovery",
    "paper_outputs/paper2_primary_shock_recovery_a32",
    "paper_outputs/paper2_primary_shock_recovery",
    "paper_outputs/paper2_final_submission",
    "paper_outputs/paper2_zero_known_defect_preoutcome",
    "paper_outputs/paper2_primary_shock_recovery_a31",
    "paper_outputs/paper2_primary_shock_recovery_manuscript",
    "paper_outputs/asean_event_registry_v3_authoritative_pit",
    "paper_outputs/asean_event_recovery_v4_end_to_end",
    "paper_outputs/asean_event_recovery_v5_vietnam_mandatory",
    "paper_outputs/asean_event_recovery_v8_final_evidence",
    "PAKDD2027_AUDIT_20261112",
    "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112",
    "repository_audit",
]

# --- licensing rules -----------------------------------------------------------------
# Licensed / commercial market data: row-level prices from the four exchanges.
LICENSED_NAMES = {
    "four_market_recovery_price_panel_v6.parquet",
    "e4_corrected_price_and_reference_flags.parquet",
    "e4_price_path_observations.parquet",
    "b0_reconstructed_paths.parquet",
}
LICENSED_HINTS = ("price_panel", "prices/", "daily_prices", "adjusted_close", "_panel_v")

# Third-party document bytes: issuer/exchange filings, their extracted text and renders.
THIRD_PARTY_DIRS = ("evidence/documents/", "evidence/text/", "evidence/pages/",
                    "evidence/acquisition/", "documents/", "filings/", "attachments/",
                    "raw_documents/", "pdf_documents/", "source_documents/", "packets/",
                    # page renders produced during the audit from third-party PDFs
                    "renders/", "renders_lo/", "renders_xs/", "stage_package/renders",
                    "cropping/", "crops/")

# Redundant / build
REDUNDANT_DIRS = ("__pycache__/", ".pytest_cache/", "vendor/", "legacy_validation/",
                  ".venv/", "node_modules/", "_t/",
                  # superseded inventory snapshots: the live INVENTORY.csv supersedes them
                  "repository_audit/_superseded/")


def classify(rel: str, size: int):
    low = rel.lower()
    name = Path(low).name

    if any(d in low for d in REDUNDANT_DIRS):
        return "REDUNDANT", "cache, vendored binary, or duplicate validation tree"
    if name in LICENSED_NAMES:
        return "LICENSED", "licensed exchange price series / derived per-observation closes"
    if any(h in low for h in LICENSED_HINTS):
        return "LICENSED", "licensed price data by path/name"
    if any(d in low for d in THIRD_PARTY_DIRS):
        return "THIRD_PARTY", "third-party disclosure document, text, render or capture"
    # Compiled extensions and DLLs are installed dependencies, never research artifacts.
    if low.endswith((".pdb", ".pyc", ".pyd", ".dll", ".so", ".dylib", ".exe", ".lib", ".obj")):
        return "REDUNDANT", "compiled dependency or build artefact (recreate from pins)"
    # Nested archives that duplicate content already counted elsewhere.
    if low.endswith(".zip") and ("independent_review_ready" in low or "evidence_package" in low):
        return "REDUNDANT", "nested delivery ZIP; contents are the READY_FOR_SUPERVISOR folder"
    return "PUBLISHABLE", "research code, config, derived result, audit record, manuscript"


def main():
    seen_hash = {}
    per_file = []
    tot = Counter()
    seen_tree = defaultdict(lambda: Counter())

    for tree in TREES:
        d = ROOT / tree
        if not d.exists():
            print(f"MISSING TREE: {tree}")
            continue
        for p in sorted(d.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT).as_posix()
            try:
                size = p.stat().st_size
            except OSError:
                continue
            cat, why = classify(rel, size)
            try:
                h = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                h = ""
            dup_of = seen_hash.get(h) if h else None
            if h and dup_of is None:
                seen_hash[h] = rel
            per_file.append({"path": rel, "tree": tree, "bytes": size, "category": cat,
                             "reason": why, "sha256": h, "duplicate_of": dup_of})
            tot[cat] += size
            seen_tree[tree][cat] += size

    print(f"{'CATEGORY':14} {'FILES':>7} {'BYTES':>14}")
    print("-" * 38)
    counts = Counter(r["category"] for r in per_file)
    for c, b in tot.most_common():
        print(f"{c:14} {counts[c]:7d} {b/1e6:11.1f} MB")
    print("-" * 38)
    print(f"{'TOTAL':14} {len(per_file):7d} {sum(tot.values())/1e6:11.1f} MB")

    # unique-bytes view: dedupe by hash
    uniq = {}
    for r in per_file:
        if r["category"] == "PUBLISHABLE" and r["sha256"] and r["sha256"] not in uniq:
            uniq[r["sha256"]] = r
    pub_bytes = sum(r["bytes"] for r in uniq.values())
    dup_saved = tot["PUBLISHABLE"] - pub_bytes
    print(f"\nPUBLISHABLE, deduplicated : {len(uniq)} files, {pub_bytes/1e6:.1f} MB")
    print(f"  duplicate bytes saved   : {dup_saved/1e6:.1f} MB")

    big = [r for r in uniq.values() if r["bytes"] > 100 * 1024 * 1024]
    print(f"  files > 100 MB (GitHub block): {len(big)}")
    for r in sorted(big, key=lambda x: -x["bytes"])[:10]:
        print(f"     {r['bytes']/1e6:7.1f} MB  {r['path']}")
    over50 = [r for r in uniq.values() if r["bytes"] > 50 * 1024 * 1024]
    print(f"  files > 50 MB (LFS territory) : {len(over50)}")

    print("\nper tree, publishable bytes:")
    for t in TREES:
        b = seen_tree[t]["PUBLISHABLE"]
        if b:
            print(f"  {b/1e6:8.1f} MB  {t}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "trees": TREES,
        "totals_bytes": dict(tot),
        "counts": dict(counts),
        "publishable_dedup_bytes": pub_bytes,
        "publishable_dedup_files": len(uniq),
        "files_over_100mb": [r["path"] for r in big],
        "files": per_file,
    }, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
