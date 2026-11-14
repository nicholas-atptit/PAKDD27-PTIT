# Seal provenance incident

Author instruction F-04: **APPROVED WITH PRESERVATION**. The release is not restored,
overwritten or resealed. This document records what happened, what it does and does not
affect, and what can and cannot be verified.

---

## 1. Two separate events

These are distinct and must not be conflated.

### Event A — the authors' README modification (2026-11-02)

| Item | Value |
|---|---|
| `SHA256SUMS.txt` written | 2026-11-02T18:26:28Z |
| Original seal verification | **2026-11-02T18:29:21.387450Z — status PASS** |
| Original `covered_bytes` | 316,187,055 |
| `README_REPRODUCE.md` modified | **2026-11-02T18:52:57.413658Z** (23.6 min after sealing) |
| Declared SHA-256 | `e2d1f624d3d4e8ee1f931f5460435ae2a369608df878dc21971701cc805d7f48` |
| Current SHA-256 | `906485d2c428558b2c876e75cb9b1dd9cfa73e94111eb4d9ddaae9d595658193` |
| Size change | +92 bytes (implied original 6,094 → current 6,186) |

The authors **disclosed this themselves** in `FINAL_VERIFICATION_RECEIPT.md`
("changed 1 (README_REPRODUCE.md) … It is documentation, not a numerical artifact").

### Event B — this audit's verification command overwrote the receipt (2026-11-12)

During the Phase 1 audit, `scripts/seal_release.py --verify` was executed. **That script
writes its receipt into the release**, replacing `SEAL_VERIFICATION.json`.

| Item | Value |
|---|---|
| Cause | `seal_release.py` writes `SEAL_VERIFICATION.json` into `ROOT` |
| Consequence | the authors' dated PASS receipt was replaced by this audit's FAIL receipt |
| Restored? | **No** — deliberately not restored |
| Original content preserved | `logs/SEAL_VERIFICATION_original_captured_phase1.json` |

This was my error. It is recorded rather than repaired because writing into the release to
"fix" it is exactly the concealment the instructions prohibit.

---

## 2. What the sealed manifest covers

`SHA256SUMS.txt` lists **1,072 files**, covering:

- all scripts (`scripts/`, `scripts/vdq/`)
- all configurations (`config/`, `inputs/`)
- all empirical outputs (`*.csv`, `*.parquet`, `*.json` at root and in `outputs/`)
- source documents and their text/page derivatives (`evidence/`)
- logs, figures, vendor libraries and nested legacy manifests

**Exclusions, by design:** `SEAL_VERIFICATION.json` and `SHA256SUMS.txt` themselves only
(the manifest cannot contain its own hash).

**Outside the manifest:** nothing in the data or code layer. The release tree has 1,073
files; 1,072 are manifested and the 1 unmanifested file is `SEAL_VERIFICATION.json`.

---

## 3. Independent hash verification

Because the release's own verify command writes into the tree, the manifest was verified
**read-only** by parsing `SHA256SUMS.txt` and recomputing every hash
(`logs/f04_manifest_verify.json`):

```
declared entries : 1072
verified OK      : 1071
missing          : 0
changed          : 1   ['README_REPRODUCE.md']
unexpected       : 0
```

The whole tree was then fingerprinted before and after the full Phase 2 pipeline ran
(`logs/release_baseline_prebuild.json` vs `logs/release_immutability_check.json`):

```
files at baseline : 1073
files now         : 1073
ADDED             : 0
REMOVED           : 0
CHANGED           : 0
RESULT: PASS — the sealed release is byte-identical to the pre-build baseline.
```

**1,071 of 1,072 manifested files match. The single mismatch is the README.**

---

## 4. Did any executable, dataset, configuration or empirical output change?

**No.** Verified two independent ways:

1. Manifest recomputation: the only mismatch is `README_REPRODUCE.md`, extension `.md`.
2. Whole-tree snapshot diff across the entire Phase 2 execution: 0 added, 0 removed,
   0 changed.

Specifically unchanged: all 24 scripts, both config files, all 14 declared analysis inputs
(recomputed 14/14 SHA-256 match — `logs/p2_input_integrity.json`), all cohort/matched/
ablation/survival CSVs, both Parquet path artifacts, and all 115 evidence documents.

---

## 5. Does this compromise reproducibility, or only release-document integrity?

**Only release-document integrity.** The distinction is concrete:

| Question | Answer | Evidence |
|---|---|---|
| Do the empirical artifacts still hash as sealed? | **Yes**, 1,071/1,072 | independent manifest recomputation |
| Did any input or output change? | **No** | whole-tree diff, 0 changes |
| Does the pipeline still reproduce? | **Yes** | Phase 2: 53/54 artifacts byte-identical, 135/135 tests, all 62 metrics PASS |
| Does the documented verify command pass? | **No** | it fails on `README_REPRODUCE.md` |
| Is the historical PASS receipt still what the file says? | **No, since my verify run** | see Event B |

The README is documentation *about* the release. Its content does not enter any computation.
Its modification therefore cannot affect any reported number, and Phase 2 demonstrates
empirically that it did not.

---

## 6. What can and cannot be verified about the original receipt

**Can be verified:**

- A PASS receipt existed at 2026-11-02T18:29:21Z covering 1,072 files / 316,187,055 bytes
  with `missing: [], unexpected: [], changed: []` — attested in two independent places: the
  authors' `FINAL_VERIFICATION_RECEIPT.md` and the receipt content captured verbatim during
  Phase 1 (`logs/SEAL_VERIFICATION_original_captured_phase1.json`).
- The manifest hash `b443586ee44d8b394a35191454520ebd521ee9e6f71daabdc5a423c9b82028de` is
  unchanged — `SHA256SUMS.txt` still hashes to that value.
- 1,071 of those 1,072 files still match it today.

**Cannot be verified:**

- The byte content of the **original** `README_REPRODUCE.md`. Only its hash
  (`e2d1f624…`) and size (6,094 bytes) are recorded; the file itself was overwritten.
  **Its original bytes are unrecoverable from this release.**
- That the original receipt file was never touched between 2026-11-02 and 2026-11-12
  before my run — no audit trail records intermediate access.
- Whether Event A (authors' README edit) was the *only* post-seal change before my run.
  It is the only one detectable *now*.

---

## 7. Current authoritative statement

The release **may not** be described as "fully intact" or "seal verified". The accurate
statement is:

> Sealed 2026-11-02 with a PASS receipt over 1,072 files. `README_REPRODUCE.md` was edited
> 23.6 minutes after sealing (+92 bytes), so the documented verify command fails on that one
> documentation file. Independent recomputation on 2026-11-12 confirms **1,071 of 1,072
> files match the manifest, 0 missing and 0 unexpected**, and all 14 declared analysis
> inputs are byte-intact. The release's own `SEAL_VERIFICATION.json` currently records a FAIL
> produced by the audit's verification command, which overwrites that file by design; the
> original PASS receipt content is preserved in this audit package. No empirical artifact,
> script or configuration has been shown to change.

---

## 8. Recommendations

1. **Do not reseal.** A reseal would erase the evidence that the README diverged.
2. **Do not restore** `SEAL_VERIFICATION.json`. Restoring it would misrepresent the current
   file state.
3. If the paper cites a verify command, change it to a **data-only** check (manifest minus
   documentation) or cite the preserved original receipt, and state which is being relied on.
4. If a clean sealed state is required for archival deposit, produce a **new** release
   directory with corrected documentation and a fresh manifest — never by editing this one.
5. Record in any accompanying README that `seal_release.py --verify` mutates the tree, so
   future users verify read-only instead.

---

## 9. Preserved artifacts

| Item | Path |
|---|---|
| Current (audit-produced) receipt | `release/SEAL_VERIFICATION.json` — FAIL, 2026-11-12 |
| Original receipt content, captured | `logs/SEAL_VERIFICATION_original_captured_phase1.json` |
| Original release manifest | `release/SHA256SUMS.txt` — unmodified, hash `b443586e…` |
| Phase 1 audit logs | `logs/event_audit_full.csv`, `logs/phase1_summary.json` |
| Independent manifest verification | `logs/f04_manifest_verify.json` |
| Whole-tree baseline / post-state | `logs/release_baseline_prebuild.json`, `logs/release_immutability_check.json` |
| Input integrity | `logs/p2_input_integrity.json` — 14/14 match |
