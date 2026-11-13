# Reproduction inputs

This folder holds what you need to understand and re-run the analysis behind the paper.

## Contents

| Path | What it is |
|---|---|
| `required_configs/run_v1.json` | The top-level pipeline configuration used for the sealed release. **Absolute `K:\...` paths are preserved deliberately** — they are provenance, showing exactly which inputs were wired in. Substitute only the `workspace` key to redirect output into your own copy. |
| `required_configs/e4_policy_v1.json` | Event-eligibility policy |
| `required_configs/final_analysis_v1.json` | Final-cohort analysis parameters |
| `required_configs/historical_qc_params_v1_1.json` | Historical QC parameters, including the **market timing cutoffs** (the 16:00 Jakarta cutoff that decides the MAPI result) |
| `required_configs/reviewed_additional_facts_v1.json` | Reviewed facts folded into the registry |
| `required_configs/reviewed_scan_facts_part1.json`, `..._part2.json`, `..._part3.json` | Facts established from reading scanned documents |
| `required_configs/reviewed_text_facts_v1.json` | Facts established from text documents |
| `required_configs/public_source_queue_v1.csv` (copy of `config/public_source_queue_v1.csv`) | Source acquisition queue |
| `required_configs/ENVIRONMENT_MANIFEST.json` | The declared research environment (pins) |
| `reproduction_commands.md` | Exact commands, including which ones are **blocked** and why |

## The two things that will trip you up

1. **`FINAL_EVENT_LEVEL_OUTCOMES.csv` has 418 rows, not 34.** It pools thirteen conditions. You
   must filter `condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"` to get the final cohort.
   Section 2 of `reproduction_commands.md` does this correctly.
2. **The matched-comparison file has 25 `MATCHED` rows but only 18 are source-linked.** The
   other 7 are same-record diagnostics and are reported separately. Filter on
   `match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"` exactly — a substring match on "SOURCE"
   also catches `..._NO_SOURCE_LINK` and doubles your sample.

## What cannot be run here

Two inputs are licence-restricted and are **not** in this package:

- the market price panel (`FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet`, SHA-256
  `f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848`), and
- the third-party disclosure documents.

Consequence: **the full pipeline cannot be re-executed from this folder alone.** Every reported
*statistic* can still be checked from the derived tables, and every *document hash* can be
verified by re-fetching from the exchange using `../evidence_manifest.csv`. See
`DATA_AVAILABILITY.md` in the repository for retrieval routes.

## Environment

CPython 3.13.5 with pandas 3.0.1, numpy 2.2.6, scipy 1.16.1, pyarrow 23.0.1, pytest 9.0.2,
matplotlib 3.10.5, openpyxl 3.1.5, pypdf 6.14.2, pypdfium2 5.14.0, Pillow 11.3.0,
requests 2.32.4, beautifulsoup4 4.13.5, cryptography 46.0.5.

`cryptography` is **not** in the declared manifest but the pipeline cannot start without it —
two of the 95 source PDFs are AES-encrypted. That is a documented gap in the release.
