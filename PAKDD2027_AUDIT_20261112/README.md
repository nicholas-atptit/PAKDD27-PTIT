# PAKDD 2027 — Phase 1 evidence audit

Phase 1 complete and reviewed. **Phase 2 is not authorised and has not been started.**

Audit date: 2026-11-12
Release audited: `K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
Manuscript audited: `PAKDD2027_LAB_FINAL_SOURCE/main.tex` (from `…LAB_COMPETITION_FINAL_20261103T001632Z`)
Scope: the 34 events in `FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS`. Read-only. No pipeline rerun.

---

## Start here

| Order | File | Why |
|---:|---|---|
| 1 | **`phase1_supervisor_decisions.md`** | **Current state: the four decisions awaiting sign-off, with evidence** |
| 2 | `evidence_summary.md` | Full Phase 1 findings, all counts, all verdicts |
| 3 | `final_34_events_audit.xlsx` | The 34-event workbook, 6 sheets |
| 4 | `events_requiring_manual_review.md` | The 20 outstanding events with the exact action each needs |
| 5 | `independent_review_findings.md` | Adversarial pass: 4 findings, 3 cleared false alarms, 12 failed attacks |

Supporting: `source_inventory.csv`, `source_provenance.md`, `environment_manifest.md`,
`logs/event_audit_full.csv`, `logs/phase1_summary.json`, `logs/rendered/` (16 page images),
`logs/pinned_env_recheck.json`, `logs/f04_manifest_verify.json`,
`logs/SEAL_VERIFICATION_original_captured_phase1.json`.

Reproduction environment: `env/pakdd2027-repro/` — CPython 3.13.5, all 12 declared pins
exact (pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1, …). Isolated from the global environment.

---

## The numbers

34 events · 27 securities · 4 markets · B0 baseline 57 events / 33 securities.

| Evidence class | n |
|---|---:|
| Strictly source-confirmed | **2** |
| Machine-interpreted, source readable | 10 |
| Machine-interpreted, re-rendered and read this audit | 1 |
| Retained under comparability policy, source readable | 3 |
| Retained under comparability policy, re-rendered this audit | 1 |
| Retained under comparability policy, image-only and unread | 10 |
| **No artifact and no exposure-register entry** | **7** |

| Impact | n |
|---|---:|
| Potentially material (evidence absent) | 7 |
| Possibly relevant | 13 |
| No identified impact | 14 |

## What held up

Every recomputation matched: 34/34 event-level measurements to ≤ 9.45e-17; B0's 627
metrics to ≤ 9.71e-17; 27/27 source hashes; 69/69 manuscript strings via the authors' own
reconciler; all 17 headline counts. Zero look-ahead violations. No fabricated data, no
fabricated hashes, no misattributed sources, no inflated counts.

## What did not

1. **SCC** — labelled strictly source-confirmed, but its own source says the transaction
   was *below the disclosure threshold*.
2. **TPIPL** — 34 events map to 33 analysis episodes; one trading path is counted twice.
3. **Six artifact-missing packets** appear in no exposure register, so the "53 missing
   packets" limitation undercounts.
4. **The release seal fails today** (pre-existing, disclosed by the authors; README edited
   post-seal; no data artifact affected).

Details, severities and recommended actions: `independent_review_findings.md`.

---

## Supervisor gate

Phase 1 is complete. Before Phase 2 can begin, a decision is needed on three open items:

- **F-01 (SCC)** — downgrade the label, or keep it and qualify the "2 confirmed" claim?
- **F-02 (TPIPL)** — is the study unit 34 events or 33 episodes?
- **F-03 (exposure registers)** — should the six undocumented packets be registered before
  the limitations section is finalised?

Phase 2 additionally requires building a pinned `pandas==3.0.1 / numpy==2.2.6 /
pyarrow==23.0.1` environment; the current venv (pandas 3.1.0) is not attributable to the
release. See `environment_manifest.md` §4.
