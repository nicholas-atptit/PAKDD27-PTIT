# Source provenance

## Where this repository came from

Copied — never moved — from the research workstation at `K:\VSEF NEW PAPER`. The original
tree was not written to, not git-initialised, and no frozen release was renamed, relocated or
rehashed in place. The workstation's own branch
`release/pit-v8.1.1-inference-label-patch` was not modified.

## Source-to-destination mapping

Every included file keeps its **original relative path**, so
`archive/publication-audit/publication/SOURCE_MANIFEST.csv` (11,778 rows) doubles as the mapping table: `repo_path`
is identical on both sides, and each row records byte size, SHA-256 and the release tree the
file came from.

## What was classified and why

The corpus was classified file by file before copying. Numbers come from
`classify_pakdd_corpus.py`, not from prose:

| Class | Files | Bytes | Included |
|---|---:|---:|---|
| PUBLISHABLE | 14,400 | 1,162.8 MB | yes, deduplicated to 11,778 files / 1,051.9 MB |
| THIRD_PARTY | 3,522 | 980.4 MB | no — licence |
| LICENSED | 372 | 154.0 MB | no — licence |
| REDUNDANT | 4,682 | 1,385.9 MB | no — cache, compiled dep, duplicate |

Full per-file record: `archive/publication-audit/publication/EXCLUSION_REGISTER.csv`.

## Corrections applied to the copied tree

Recorded in `archive/publication-audit/publication/PRERELASE_CORRECTIONS.json`:

1. **9 third-party AWS key-ID occurrences redacted.** An expired presigned-URL key ID belonging
   to a scanned Vietnamese government portal, embedded in scraped web-search payloads. Not our
   credential, but a key ID should not be republished. Surrounding URLs left intact.
2. **`archive/repository-audit/INVENTORY.csv` filtered from 143,612 to 22,558 rows** (56.4 MB → 8.4 MB).
   The original enumerated every file under the research root, including unrelated papers whose
   paths and hashes must not be published.
3. **Path-resolution layer added** (`scripts/pakdd_paths.py`). The frozen code contains absolute
   `K:\VSEF NEW PAPER` references; those files are preserved byte-identically and the redirect
   happens through `PAKDD27_DATA_ROOT` instead of editing them.

## What is NOT here, and where it is

Licensed price panels and third-party disclosure bytes stay on the research workstation and are
described by hash and retrieval route in `DATA_AVAILABILITY.md`. Nothing was deleted from the
originals.
