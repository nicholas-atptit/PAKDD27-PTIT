"""Write DATASET_SCHEMAS.md from the actual output files (column, dtype, non-null, example)."""
from pathlib import Path
import pandas as pd
WS = Path(__file__).resolve().parents[1]; O = WS / 'outputs'
files = ['CORRECTED_EVENT_REGISTRY.csv', 'EVENT_ADJUDICATION_LEDGER.csv', 'DISCLOSURE_CLASSIFICATION_EVALUATION.csv',
         'CORRECTED_PRICE_VALIDITY_FLAGS.parquet', 'CORRECTED_EVENT_TIMELINE.csv', 'CORRECTED_OUTCOME_COHORT.parquet',
         'CORRECTED_EVENT_LEVEL_OUTCOMES.csv', 'QC_DETECTION_EFFECTIVENESS.csv', 'QC_ERROR_CONFUSION_MATRICES.csv',
         'QC_FALSE_POSITIVE_FALSE_NEGATIVE_AUDIT.csv', 'BASELINE_VS_CORRECTED_RESULTS.csv', 'QC_ABLATION_RESULTS.csv',
         'EVENT_LEVEL_CHANGE_ATTRIBUTION.csv', 'COHORT_COMPOSITION_CHANGES.csv', 'CENSORING_AND_RISK_SET_CHANGES.csv']
L = ['# Dataset Schemas (generated from the output files by scripts/write_schemas.py)', '',
     'Prices are deliberately not redistributed in CORRECTED_PRICE_VALIDITY_FLAGS.parquet (keys and flags only).', '']
for f in files:
    d = pd.read_parquet(O / f) if f.endswith('.parquet') else pd.read_csv(O / f, low_memory=False)
    L += [f'## {f}', '', f'Rows: {len(d)}; columns: {d.shape[1]}', '', '| column | dtype | non-null | example |', '|---|---|---|---|']
    for c in d.columns:
        ex = d[c].dropna().astype(str).head(1).tolist()
        L.append(f"| {c} | {d[c].dtype} | {int(d[c].notna().sum())} | {(ex[0][:60] if ex else '').replace('|', '/')} |")
    L.append('')
(WS / 'DATASET_SCHEMAS.md').write_text('\n'.join(L), encoding='utf-8'); print('schemas written', len(files))
