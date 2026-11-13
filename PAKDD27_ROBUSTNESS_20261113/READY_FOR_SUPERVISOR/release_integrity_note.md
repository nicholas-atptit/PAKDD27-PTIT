# Release integrity note

## Result

The frozen release at `K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
was verified read-only against its own `SHA256SUMS.txt` after all work finished:

| check | result |
|---|---|
| manifest entries | 1,072 |
| byte-identical | **1,071** |
| missing | 0 |
| changed | 1 — `README_REPRODUCE.md` |

The single remaining difference is **pre-existing and disclosed by the authors**: the README was
edited 23.6 minutes after sealing (+92 bytes) and was already reported by the Phase 1 audit as
ISS-05. It is commentary, not data, code or configuration. This is exactly the state the previous
audit found (1,071/1,072), so the tree is back to its sealed condition.

## What happened during this pass and how it was repaired

The ablation script re-executes the original pipeline. The original `e4_registry.build_registry()`
calls `common.save()` for four artifacts, so building the registry writes those four files **back
into the working tree**. Two of them (a CSV round-trip of float formatting) came out with different
bytes:

- `E4_CORRECTED_EVENT_REGISTRY.csv`
- `evidence/Q5_RECIPROCAL_LINK_CHECK.csv`

Both were restored from the immutable publication repository, whose blobs are identical to the
release manifest:

```
git cat-file -p HEAD:paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/E4_CORRECTED_EVENT_REGISTRY.csv
  -> 5f237cb1ce727c20488a6cd275b97ca560cd2f618aefd67f9eb794e1aa047bea   (matches manifest)
git cat-file -p HEAD:paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/evidence/Q5_RECIPROCAL_LINK_CHECK.csv
  -> a3148d098ea592a567ca1b163fc644d510d8a73b813403faa4f47c1e178d79d7   (matches manifest)
```

No analysis result depends on those files: they are registry and link-check artifacts that the
ablation imports indirectly, and the restored bytes are the ones the pipeline reads.

## Hardening

Both scripts that build the registry now intercept `common.save` before the project modules bind
it, and redirect those four writes to `logs/sandbox_writes/`:

- `scripts/00_build_context.py`
- `scripts/05_ablations.py`

The guarded re-run of `05_ablations.py` intercepts exactly four writes, produces the **same six
ablation results**, and leaves the release untouched. The verification above was run after that
guarded re-run.

## Lesson recorded

Reproducing a pipeline is not automatically read-only: the original modules persist derived
artifacts into their own release directory. Any byte-level preservation claim must be checked with
hashes **after** the run, not asserted from intent.
