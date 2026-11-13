"""Initial checksum-first preservation and additive source intake."""
from common import *
import shutil


def main():
    lock=ROOT/'evidence/INITIAL_PRESERVATION_MANIFEST.csv'
    if lock.exists():raise RuntimeError('Initial lock already exists; use verify_preservation.py, never overwrite it')
    files=set()
    for folder in [SRC,HUM,HIST]:
        files.update(p for p in folder.rglob('*') if p.is_file())
    inputs=read(HUM/'evidence/INPUT_SOURCE_HASHES.csv')
    files.update(Path(p) for p in inputs.path)
    files.add(Path(CFG['human_workbook']))
    for ext in ['md','yaml']:files.add(REPO/'paper_outputs/asean_event_recovery_v7_census_closure'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext))
    rows=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]
    save(pd.DataFrame(rows),'evidence/INITIAL_PRESERVATION_MANIFEST.csv')
    checks={str(p):manifest_check(p,p/'SHA256SUMS.txt') for p in [SRC,HUM,HIST,CLOSE]}
    write('evidence/INITIAL_HISTORICAL_MANIFEST_VERIFICATION.json',checks)
    for name in ['HUMAN_AI_LABEL_COMPARISON.csv','HUMAN_INFORMED_EVENT_REGISTRY.csv','HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv',
                 'FINAL_HUMAN_REFERENCED_RESULTS.csv','HUMAN_FALSE_NEGATIVE_LEDGER.csv','EVENT_LEVEL_CHANGE_ATTRIBUTION.csv','HUMAN_CANONICAL_EVENT_RECONCILIATION.csv']:
        shutil.copy2(HUM/name,ROOT/'inputs'/name)
    shutil.copy2(Path(CFG['human_workbook']),ROOT/'inputs/label.xlsx')
    for ext in ['md','yaml']:
        p=REPO/'paper_outputs/asean_event_recovery_v7_census_closure'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext)
        shutil.copy2(p,ROOT/'inputs'/p.name)
    shutil.copytree(HUM/'historical_source/vdq',ROOT/'scripts/vdq',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy2(HUM/'historical_source/config/qc_params_v1_1.json',ROOT/'config/historical_qc_params_v1_1.json')
    shutil.copy2(SRC/'DOCUMENT_EVIDENCE_INVENTORY.csv',ROOT/'inputs/PRIOR_DOCUMENT_EVIDENCE_INVENTORY.csv')
    shutil.copy2(SRC/'MANUAL_SOURCE_ACQUISITION_QUEUE.csv',ROOT/'inputs/PRIOR_SOURCE_MISSING_66.csv')
    for name in ['HELDOUT_STRATA.csv','HELDOUT_SAMPLE_KEY.csv']:shutil.copy2(HIST/'evidence'/name,ROOT/'inputs'/name)
    inv=read(SRC/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    originals=inv[inv.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'])].copy()
    documents=[]
    for h,g in originals.groupby('sha256'):
        r=g.iloc[0];p=Path(r.path);assert sha(p)==h
        target=ROOT/'evidence/documents'/(h+p.suffix.lower());shutil.copy2(p,target)
        documents.append({'document_id':h,'sha256':h,'path':str(target.relative_to(ROOT)), 'original_path':str(p),
                          'format':p.suffix.lower().lstrip('.'),'packet_ids':';'.join(sorted(set(g.packet_id))),
                          'event_ids':';'.join(sorted(set(g.event_id))),'source_urls':';'.join(sorted(set(g.source_url))),
                          'captured_at_utc':';'.join(sorted(set(g.acquisition_timestamp_utc))),'origin':'PRIOR_VERIFIED_PUBLIC_OFFICIAL_CAPTURE'})
    save(pd.DataFrame(documents),'evidence/DOCUMENT_MANIFEST.csv')
    write('evidence/INITIAL_PRESERVATION_RECEIPT.json',{'created_at_utc':utc(),'protected_files':len(rows),'original_documents':len(documents),
          'human_workbook_matches_prior':sha(ROOT/'inputs/label.xlsx')==sha(HUM/'inputs/label.xlsx'),
          'preexisting_historical_parent_mismatches':checks[str(HIST)]['changed'],'historical_parent_mismatches_repaired':False})
    log({'protected':len(rows),'documents':len(documents),'historical_manifest_checks':checks})


if __name__=='__main__':main()
