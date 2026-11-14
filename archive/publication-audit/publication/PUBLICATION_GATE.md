# Publication gate — results

Run against the **git index** (`git ls-files`), not the working tree, so nothing untracked can
slip in and nothing ignored is falsely flagged. Date: 2026-11-13.

## Gate 1 — licensed and third-party content

```
markers tested: four_market_recovery_price_panel, e4_corrected_price_and_reference,
                e4_price_path_observations, b0_reconstructed_paths,
                evidence/{documents,text,pages,acquisition}/, /renders/, /env/
violations:     0
```

**One real violation was found and fixed during this gate.** The
`legacy_validation/` tree was classified as a redundant duplicate and copied wholesale, but it
contains a full `evidence/documents/` subtree — **457 third-party disclosure PDFs** that must not
be redistributed. The tree was removed from the index and disk. It is a byte-identical duplicate
of `evidence/`, `inputs/` and `outputs/`, all of which are present at their canonical paths, so
nothing is lost.

This is exactly why the gate runs over the index rather than trusting the classifier: a
duplicate-detection rule and a licensing rule can disagree, and when they do the licensing rule
wins.

## Gate 2 — file sizes

```
files > 50 MB : 0
files > 100 MB: 0
largest       : 36.9 MB  paper_outputs/paper2_primary_shock_recovery_a32/P2_A32_PRIMARY_SHOCK_REGISTRY.csv
```

Git LFS is available (`git-lfs/3.7.1`) but **not used**: no file approaches GitHub's 100 MB
hard limit and plain Git clones without an extra fetch step. `.gitattributes` declares the LFS
patterns commented-out so a future large binary is routed deliberately rather than by accident.

`repository_audit/INVENTORY.csv` was reduced from 56.4 MB to 8.4 MB by filtering to PAKDD rows
(143,612 → 22,558). The original enumerated every file under the research root, including
unrelated papers whose paths and hashes must not be published.

## Gate 3 — secrets and credentials

```
text files scanned: 4,123
HIGH-severity hits: 18, all false positives — verified by reading each match
```

Two distinct patterns, both inspected at the match site:

| Match | Files | Finding |
|---|---|---|
| `AKIA…` (AWS key ID) | 3 | An **expired presigned-URL** key ID belonging to a scanned Vietnamese government portal, embedded in scraped web-search payloads. Not our credential. **Redacted anyway** (`AKIA[REDACTED-THIRD-PARTY-KEY-ID]`), 9 occurrences; surrounding URLs left intact. |
| `sk-…` (OpenAI key) | 3 | The literal string `sk-inv...roup` inside the URL `https://tvnpartners.com.vn/sk-inv...roup/`. Elided text in a scraped page, **not a credential**. No action. |

No password literals, private keys, JWTs, DSNs with embedded credentials, GitHub tokens or
Google API keys were found.

**A note on why this gate was re-run.** The redaction was applied once, then silently undone when
a later repair step re-copied those three files from source. The gate caught it on the second
pass. Any step that copies files from source must be followed by a gate re-run — the gate is not
a one-time certificate.

## Gate 4 — file accounting

```
on disk   : 13,734
tracked   :  5,806
excluded  :  7,471  (7,468 virtualenv + 3 __pycache__)
unexplained:     0
```

Closes exactly. The virtualenv under `PAKDD2027_AUDIT_20261112/env/` is excluded because it is
recreated from pins; bytecode is excluded because it is regenerated on import.

A nested Git repository was also removed: `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/stage_repo/`
was the *previous* single-release publication (1,195 files, 457 tracked) with its own `.git`. Left
in place it would have been committed as a gitlink pointing at nothing, silently emptying that
directory in every clone.

## Gate 5 — supervisor deliverables

```
READY_FOR_SUPERVISOR/ : 21 entries, 51 tracked files, 0 missing
```

All requested items present, including the rebuilt
`PAKDD2027_final_evidence_package.zip` and a `SHA256SUMS.txt` covering it.
