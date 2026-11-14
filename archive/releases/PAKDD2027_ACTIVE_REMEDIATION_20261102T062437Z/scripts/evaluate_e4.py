"""Probability-sample bounds, partial-link QC and genuinely fresh sampling.

The original 176 records are development data after rule revision. No event-population
HT estimator is constructed without event-cluster inclusion probabilities.
"""
from common import *
from vdq import io, registry_qc as rq
from e4_registry import pair_match
import importlib.util
from itertools import combinations

def ht(g,column):
    rows=[]
    for (market,stratum),s in g.groupby(['market','stratum']):
        n=len(s);N=int(s.population_n.iloc[0]);y=s[column].astype(float)
        est=N*y.mean();var=N*N*(1-n/N)*y.var(ddof=1)/n if n>1 else np.nan
        rows.append(dict(market=market,stratum=stratum,metric=column,sample_n=n,population_n=N,ht_total=est,variance=var,se=np.sqrt(var),ci95_lo=max(0,est-1.959963984540054*np.sqrt(var)),ci95_hi=min(N,est+1.959963984540054*np.sqrt(var)),estimate_unit='DISCLOSURES_NOT_UNDERLYING_EVENTS',reference_status='SOURCE_FEATURE_DEVELOPMENT_SAMPLE_NORMAL_DESIGN_APPROXIMATION'))
    d=pd.DataFrame(rows);v=d.variance.sum();est=d.ht_total.sum();N=d.population_n.sum()
    rows.append(dict(market='ALL',stratum='ALL',metric=column,sample_n=len(g),population_n=N,ht_total=est,variance=v,se=np.sqrt(v),ci95_lo=max(0,est-1.959963984540054*np.sqrt(v)),ci95_hi=min(N,est+1.959963984540054*np.sqrt(v)),estimate_unit='DISCLOSURES_NOT_UNDERLYING_EVENTS',reference_status='SOURCE_FEATURE_DEVELOPMENT_SAMPLE_NORMAL_DESIGN_APPROXIMATION'))
    return rows

def confusion(pred,truth_,mask):
    p=np.asarray(pred)[mask];y=np.asarray(truth_)[mask]
    tp=int((p&y).sum());fp=int((p&~y).sum());fn=int((~p&y).sum());tn=int((~p&~y).sum())
    precision=tp/(tp+fp) if tp+fp else np.nan;recall=tp/(tp+fn) if tp+fn else np.nan
    return dict(evaluated=len(p),TP=tp,FP=fp,FN=fn,TN=tn,precision=precision,recall=recall,F1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else np.nan)

def sample_targets(sample):
    """Separate primary-disclosure targets from documents about valid older events.

    Upper scenarios include unresolved roles, but never known proposals or follow-ups.
    These are disclosure-level classification scenarios, not event-population totals.
    """
    sample=sample.copy()
    valid=sample.underlying_event_validity.eq('VALID');possible=sample.underlying_event_validity.ne('NOT_ELIGIBLE')
    sample['documents_about_qualifying_underlying_lower']=valid.astype(int)
    sample['documents_about_qualifying_underlying_upper']=possible.astype(int)
    initial=sample.disclosure_role.str.startswith('INITIAL_')
    unknown=sample.disclosure_role.isin(['UNRESOLVED','PKPU_PROCEEDING_STAGE_UNRESOLVED'])
    old_event=sample.underlying_first_public_entry_status.eq('OUTSIDE_ENTRY_WINDOW')
    sample['qualifying_disclosure_lower']=(valid&initial&sample.source_qualifying_record.map(truth)&~old_event).astype(int)
    sample['qualifying_disclosure_upper']=(possible&(initial|unknown)&~old_event).astype(int)
    in_window=sample.underlying_first_public_entry_status.eq('IN_ENTRY_WINDOW_UNDER_WORKING_EVENT_UNIT')
    sample['initial_qualifying_lower']=(sample.qualifying_disclosure_lower.eq(1)&in_window).astype(int)
    sample['initial_qualifying_upper']=sample.qualifying_disclosure_upper
    return sample

def main():
    ev=read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv');ei=ev.set_index('event_id');labels=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    sample=read(ROOT/'inputs/HELDOUT_SAMPLE_KEY.csv').rename(columns={'event_id_v9':'event_id'})
    strata=read(ROOT/'inputs/HELDOUT_STRATA.csv');sample=sample.merge(strata,on=['market','stratum'],validate='many_to_one')
    cols=['event_id','underlying_event_id','canonical_event_id','underlying_event_validity','underlying_first_public_entry_status','earliest_supported_qualifying_public_id','disclosure_role','source_qualifying_record','source_hash','source_original_document_available','evidence_tier','original_registry_member','original_pipeline_label','reason_code']
    sample=sample.merge(ev[cols],on='event_id',validate='one_to_one');sample['inclusion_probability']=sample.sample_n.astype(int)/sample.population_n.astype(int);sample['sampling_weight']=1/sample.inclusion_probability
    sample['source_original_available']=sample.source_original_document_available.map(truth);sample['unresolved']=sample.underlying_event_validity.eq('UNRESOLVED')
    sample=sample_targets(sample)
    sample['follow_up_or_duplicate']=sample.disclosure_role.isin(['FOLLOW_UP','OUTCOME_NOTICE','AMENDMENT','IMPLEMENTATION_NOTICE','PETITION_OR_HEARING_UPDATE'])
    sample['event_population_total_status']='NOT_IDENTIFIABLE_EVENT_CLUSTER_INCLUSION_PROBABILITIES_UNKNOWN'
    save(sample,'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv')
    estimates=[]
    for c in ['qualifying_disclosure_lower','qualifying_disclosure_upper','documents_about_qualifying_underlying_lower','documents_about_qualifying_underlying_upper','initial_qualifying_lower','initial_qualifying_upper','unresolved','source_original_available','follow_up_or_duplicate']:estimates+=ht(sample,c)
    save(pd.DataFrame(estimates),'E4_FALSE_EXCLUSION_ESTIMATES.csv')
    base_ids=set(ev[ev.original_registry_member.map(truth)].underlying_event_id)
    observed=sample[sample.underlying_event_validity.eq('VALID')].groupby('underlying_event_id').agg(observed_sample_documents=('event_id','size'),observed_initial_documents=('initial_qualifying_lower','sum'),first_public_entry_status=('underlying_first_public_entry_status','first')).reset_index()
    observed['already_represented_underlying_baseline']=observed.underlying_event_id.isin(base_ids);observed['population_total']='NOT_ESTIMABLE'
    observed['registry_omission_status']=np.where(observed.already_represented_underlying_baseline,'ALREADY_REPRESENTED_UNDERLYING',np.where(observed.first_public_entry_status.eq('OUTSIDE_ENTRY_WINDOW'),'PREWINDOW_EVENT_UPDATE_NOT_REGISTRY_OMISSION',np.where(observed.first_public_entry_status.eq('IN_ENTRY_WINDOW_UNDER_WORKING_EVENT_UNIT'),'SOURCE_SUPPORTED_OMITTED_EVENT_UNDER_WORKING_RULES','UNRESOLVED_FIRST_PUBLIC_CHRONOLOGY')))
    save(observed,'outputs/E4_OBSERVED_DISTINCT_OMITTED_EVENTS.csv')
    # Keep all 66 historical tracing rows separate, including any overlap with development IDs.
    trace=read(ROOT/'inputs/NONPROBABILITY_TRACING_CANDIDATES.csv');trace=trace.merge(ev[['event_id','underlying_event_validity','reason_code','source_hash','canonical_event_id']],left_on='record_id',right_on='event_id',how='left',validate='one_to_one')
    trace['probability_sample_overlap']=trace.record_id.isin(sample.event_id);trace['sampling_weight']='NOT_APPLICABLE_NONPROBABILITY';save(trace,'outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv')
    # Source identity pairs are partial reference observations, never a closed-world Q5 gold set.
    hist=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv');hist=hist[hist.condition=='H1_HUMAN_DECISIVE_CORRECTIONS'].set_index('event_id')
    pairs=[]
    for _,g in ev[ev.source_hash.ne('')&ev.source_event_key.ne('')].groupby('security_id'):
        for a,b in combinations(g.to_dict('records'),2):
            expected=a['source_event_key']==b['source_event_key']
            olda=hist.loc[a['event_id'],'canonical_event_id'] if a['event_id'] in hist.index else '';oldb=hist.loc[b['event_id'],'canonical_event_id'] if b['event_id'] in hist.index else ''
            pairs.append(dict(left_event_id=a['event_id'],right_event_id=b['event_id'],expected_same=expected,source_left=a['source_hash'],source_right=b['source_hash'],historical_comparison=pair_match(olda,oldb),e4_comparison=pair_match(a['canonical_event_id'],b['canonical_event_id']),reference_scope='SOURCE_CASE_OR_TRANSACTION_IDENTITY_PARTIAL_DEVELOPMENT_REFERENCE'))
    pairs=pd.DataFrame(pairs);save(pairs,'outputs/E4_SOURCE_IDENTITY_PAIR_EVALUATION.csv')
    qc=[]
    legacy_pairs=read(SRC/'outputs/QC4_ALL_SAME_SECURITY_PAIRS.csv')
    legacy_pairs['e4_safe_comparison']=[pair_match(a,b) for a,b in zip(legacy_pairs.machine_canonical_a,legacy_pairs.machine_canonical_b)]
    save(legacy_pairs,'outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv')
    mask=legacy_pairs.e4_safe_comparison.ne('NOT_APPLICABLE').to_numpy()
    qc.append(dict(evaluation='Historical pair repair against literal partial Q5 links',scope='PARTIAL_Q5_AGREEMENT_NOT_CANONICALIZATION_ACCURACY',records=len(legacy_pairs),abstained=int((~mask).sum()),**confusion(legacy_pairs.e4_safe_comparison.eq('SAME_EVENT'),legacy_pairs.q5_linked_after_closure.map(truth),mask)))
    for name,col in [('H1 historical source-evaluable pair behavior','historical_comparison'),('E4 source-evaluable pair behavior','e4_comparison')]:
        mask=pairs[col].ne('NOT_APPLICABLE').to_numpy();qc.append(dict(evaluation=name,scope='PARTIAL_SOURCE_REFERENCE_IN_SAMPLE',records=len(pairs),abstained=int((~mask).sum()),**confusion(pairs[col].eq('SAME_EVENT'),pairs.expected_same,mask)))
    # Genuine human judgments remain original; Q1 disagreement is agreement, not a five-axis accuracy verdict.
    h=labels.merge(ev[['event_id','underlying_event_validity','source_qualifying_record','source_hash']],on='event_id',validate='many_to_one')
    mask=h.human_consensus.isin(['YES','NO']).to_numpy();pred=h.underlying_event_validity.eq('VALID')&h.source_qualifying_record.map(truth)
    qc.append(dict(evaluation='Q1 literal document-shock agreement',scope='GENUINE_USER_SUPPLIED_LABELS_DIFFERENT_EVENT_ROLE_CONSTRUCT_NOT_POPULATION_ACCURACY',records=len(h),abstained=int((~mask).sum()),**confusion(pred,h.human_consensus.eq('YES'),mask)))
    # Frozen automatic flags against independent original-source factual attributes.
    objective=ev.source_hash.ne('')&(ev.underlying_event_validity.eq('NOT_ELIGIBLE')|ev.strict_source_confirmed.map(truth))&ev.original_pipeline_label.ne('NEW_PUBLIC_SOURCE_NOT_IN_ORIGINAL_PIPELINE')
    qc.append(dict(evaluation='Historical semantic exclusion on source-verifiable polar cases',scope='PRIMARY_SOURCE_FACTS_CODEX_REVIEW_IN_SAMPLE_RULE_VERIFICATION',records=len(ev),abstained=int((~objective).sum()),**confusion(ev.original_pipeline_label.eq('CONFIRMED_INVALID'),ev.underlying_event_validity.eq('NOT_ELIGIBLE'),objective.to_numpy())))
    for m,g in ev.groupby('market'):
        qc.append(dict(evaluation='Source coverage',scope='DEVELOPMENT_RECORD_CENSUS',market=m,records=len(g),original_source_records=int(g.source_original_document_available.map(truth).sum()),source_or_context_records=int(g.source_hash.ne('').sum()),evidence_unavailable=int(g.source_hash.eq('').sum()),unresolved=int(g.underlying_event_validity.eq('UNRESOLVED').sum()),precision=np.nan,recall=np.nan,F1=np.nan))
    save(pd.DataFrame(qc),'E4_QC_DETECTION_RESULTS.csv')
    outside=ev[ev.sampling_frame_membership=='OUTSIDE_ORIGINAL_EXCHANGE_DISCLOSURE_FRAME'].copy()
    outside['probability_weight']='NOT_APPLICABLE_OUTSIDE_ORIGINAL_FRAME';save(outside,'outputs/E4_NEW_SOURCE_INTAKE_EVENTS.csv')
    # Fresh random sample after policy freeze; exclude all prior reviewed/traced event IDs.
    policy=json.loads((ROOT/'config/e4_policy_v1.json').read_text());rng=np.random.default_rng(policy['fresh_evaluation_seed'])
    frame=ROOT/'evidence/FRESH_SAMPLE_FRAME_V1.csv'
    if frame.exists():pool=read(frame)
    else:
        pool=io.population();pool=pool[~pool.event_id_v9.isin(set(ev.event_id)|set(trace.record_id))]
        save(pool[['event_id_v9','market','security_id','ticker','event_date','headline_or_description']],'evidence/FRESH_SAMPLE_FRAME_V1.csv')
    spec=importlib.util.spec_from_file_location('raw_evidence_reader',CLOSE/'scripts/build_evidence_index.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);raw=m.load_raw();bysec=dict(tuple(raw.groupby('security_id')))
    fresh=[]
    for market,g in pool.groupby('market',sort=True):
        g=g.sort_values('event_id_v9');indices=rng.choice(len(g),size=min(policy['fresh_evaluation_n_per_market'],len(g)),replace=False)
        for rr in g.iloc[indices].itertuples():
            hit=m.match(bysec,rr.security_id,rr.headline_or_description,rr.event_date)
            row=dict(event_id=rr.event_id_v9,market=market,security_id=rr.security_id,ticker=rr.ticker,event_date=rr.event_date,headline=rr.headline_or_description,seed=policy['fresh_evaluation_seed'],sampling_frame_n=len(g),sample_n=len(indices),inclusion_probability=len(indices)/len(g),sampling_weight=len(g)/len(indices),source_availability='OFFICIAL_LOCAL_RECORD_MATCHED_ORIGINAL_ATTACHMENT_NOT_CAPTURED' if hit is not None else 'NO_LOCAL_OFFICIAL_RECORD_MATCH',source_file=hit.file if hit is not None else '',source_url=hit.url if hit is not None else '',source_attachments=hit.attachments if hit is not None else '',genuine_human_reference='',performance_status='NOT_ESTIMABLE_NO_INDEPENDENT_REFERENCE_JUDGMENTS')
            row['development_overlap_after_initial_draw']=rr.event_id_v9 in set(ev.event_id)
            fresh.append(row)
    save(pd.DataFrame(fresh),'outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv')
    draw=ROOT/'evidence/FRESH_SAMPLE_DRAW_V1.csv'
    if draw.exists():assert set(read(draw).event_id)=={r['event_id'] for r in fresh},'Fresh evaluation IDs must never be silently redrawn'
    else:save(pd.DataFrame(fresh),'evidence/FRESH_SAMPLE_DRAW_V1.csv')
    source_paths=sorted({REPO/r['source_file'] for r in fresh if r['source_file']})
    save(pd.DataFrame([dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in source_paths]),'evidence/FRESH_SAMPLE_SOURCE_HASHES.csv')
    # Exact-record recovery is distinguished from a document covering a later event stage.
    missing=read(ROOT/'inputs/PRIOR_SOURCE_MISSING_66.csv');acq=read(ROOT/'evidence/acquisition/REQUEST_RESULTS.csv');docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv');res=[]
    route_notes=json.loads((ROOT/'evidence/ADDITIONAL_ROUTE_LIMITATIONS.json').read_text())['entries']
    for r in missing.to_dict('records'):
        ds=docs[docs.event_ids.map(lambda v:r['event_id'] in v.split(';')) & ~docs.origin.str.contains('DISTRIBUTOR_COPY|NOT_PACKET_ORIGINAL',regex=True)]
        alias=set(labels[labels.event_id.eq(r['event_id'])].packet_id)
        attempt=acq[acq.packet_ids.map(lambda v:bool(alias&set(v.split(';'))))]
        x=ei.loc[r['event_id']]
        notes=[v for v in route_notes if alias&set(v['packet_ids'].split(';'))]
        r.update(e4_exact_record_original_recovered=len(ds)>0,recovered_hashes=';'.join(ds.sha256),e4_new_request_count=len(attempt),e4_new_request_statuses=';'.join(sorted(set(attempt.status))),
                 current_underlying_validity=x.underlying_event_validity,current_disclosure_role=x.disclosure_role,current_reason_code=x.reason_code,
                 precise_missing_fact=(x.unresolved_dependencies+'; exact sampled original: '+r['exact_disclosure_title']) if not len(ds) else 'See reviewed source facts and remaining semantic uncertainties',
                 consequence='SOURCE_EVIDENCE_AVAILABLE_SEMANTIC_AND_MEASUREMENT_GATES_SEPARATE' if len(ds) else 'EXCLUDED_BY_METADATA_OR_CONTEXT_RULE_NOT_EXACT_DOCUMENT_VALIDATED' if x.underlying_event_validity=='NOT_ELIGIBLE' else 'NO_STRICT_SOURCE_MEMBERSHIP; WORKING_INTERPRETATION_OR_EXPLICIT_UNRESOLVED_SCENARIO_ONLY',
                 prior_attempt_receipt='Preserved source release evidence/ACQUISITION_RESULTS.csv; blocked hosts are not retried without a new route',
                 shared_packet_aliases=';'.join(sorted(alias)),
                 alternate_route_limitations='; '.join(v['status']+': '+v['basis'] for v in notes),
                 e4_casework_status='RECOVERED_ORIGINAL' if len(ds) else 'PUBLIC_ISSUER_OR_ALTERNATE_ROUTE_ATTEMPTED_NO_EXACT_ORIGINAL' if len(attempt) else 'PRIOR_BLOCK_REUSED_NO_ACCESSIBLE_ALTERNATIVE_ORIGINAL_LOCATED')
        res.append(r)
    save(pd.DataFrame(res),'SOURCE_MISSING_RESIDUAL.csv')
    write('outputs/EVALUATION_SUMMARY.json',dict(probability_sample_n=len(sample),source_documents_in_sample=int(sample.source_original_available.sum()),unresolved_sample_n=int(sample.unresolved.sum()),observed_source_valid_distinct_underlying_n=len(observed),source_supported_inwindow_omitted_events_n=int(observed.registry_omission_status.eq('SOURCE_SUPPORTED_OMITTED_EVENT_UNDER_WORKING_RULES').sum()),historical_nonprobability_candidates_n=len(trace),fresh_sample_n=len(fresh),fresh_seed=policy['fresh_evaluation_seed'],registry_completeness='NOT_IDENTIFIABLE_AS_EVENT_POPULATION_TOTAL',genuine_H4_available=False))
    log('E4 evaluations and fresh sampling executed. Missing-source casework remains explicitly itemized.')

if __name__=='__main__':main()
