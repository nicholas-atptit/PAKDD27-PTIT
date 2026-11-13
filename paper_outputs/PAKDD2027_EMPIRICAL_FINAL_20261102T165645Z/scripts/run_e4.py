"""Deterministic E4 registry and financial rebuild; saved historical conditions stay immutable."""
from common import *
from vdq import io, price_qc, pipeline, estimands as es
from e4_registry import build_registry
from e4_measure import measure

CONDITIONS={'E4_SOURCE_SUPPORTED_REMEDIATION':'MAIN','E4_STRICT_SOURCE_CONFIRMED':'STRICT',
 'E4_UNRESOLVED_SENSITIVITY_EXCLUDE_UNRESOLVED':'EXCLUDE_UNRESOLVED',
 'E4_UNRESOLVED_SENSITIVITY_INCLUDE_POSSIBLE':'INCLUDE_POSSIBLE',
 'E4_UNRESOLVED_SENSITIVITY_COMPLETION_ONLY':'COMPLETION_ONLY',
 'E4_UNRESOLVED_SENSITIVITY_BROAD_LITIGATION_PROCESS':'BROAD_LITIGATION_PROCESS',
 'E4_UNRESOLVED_SENSITIVITY_SEQUENTIAL_SAME_SESSION':'SEQUENTIAL_SAME_SESSION_BOUNDARY'}

def nonempty_boundary(v):return pd.notna(pd.to_datetime(v,errors='coerce'))

def load_historical():
    o=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv')
    for c in ['c_full','mrl_full','t_bottom','rec_obs','duration','first_obs_rel','mrl_20','mrl_40','mrl_60','mrl_100','post_rec_n','reference_price']:
        o[c]=pd.to_numeric(o[c],errors='coerce')
    for c in ['recovered','relapse_elig','relapse','overlap_100','frozen_strict_technical']:o[c]=o[c].map(truth)
    return o

def main():
    params=json.loads((ROOT/'config/historical_qc_params_v1_1.json').read_text(encoding='utf-8'))
    policy=json.loads((ROOT/'config/e4_policy_v1.json').read_text(encoding='utf-8'))
    log('Classifying permitted price panel with preserved QC parameters.')
    prices=price_qc.classify(io.panel(),params,price_qc.suspension_evidence(io.population()))
    ctx=pipeline.build_context(params,prices);ev=build_registry(ctx)
    (ROOT/'outputs').mkdir(exist_ok=True)
    save(io.input_checksums(),'evidence/ANALYSIS_INPUT_CHECKSUMS.csv')
    summaries=[];cohorts=[];outcomes=[];paths=[];curves=[];market=[];boot=[];runs={}
    jobs=[(name,scenario,None) for name,scenario in CONDITIONS.items()]+[(f'E4_WITHOUT_{g.upper()}','MAIN',g) for g in pipeline.GATES]
    for name,scenario,omit in jobs:
        log(f'Running {name}');r=measure(ctx,ev,scenario,omit);runs[name]=r
        summaries.append(dict(condition=name,**r['summary'],evidence_status='E4_RECOMPUTED_SOURCE_AND_UNCERTAINTY_CONFIG'))
        for key,store_ in [('cohort',cohorts),('outcomes',outcomes),('paths',paths)]:
            d=r[key].copy();d['condition']=name;store_.append(d)
        o=r['outcomes']
        if len(o):
            c=es.km(o.duration,o.recovered);c['condition']=name;curves.append(c)
            for m,g in o.groupby('market'):market.append(dict(condition=name,market=m,**es.summarize(g)))
            if name in CONDITIONS:
                boot.append(dict(condition=name,**es.cluster_bootstrap(o,policy['bootstrap_reps'],policy['bootstrap_seed'])))
    fullco=pd.concat(cohorts,ignore_index=True);fullo=pd.concat(outcomes,ignore_index=True);fullpaths=pd.concat(paths,ignore_index=True)
    fullco.to_parquet(ROOT/'E4_CORRECTED_OUTCOME_COHORT.parquet',index=False)
    save(fullo,'E4_EVENT_LEVEL_OUTCOMES.csv');fullpaths.to_parquet(ROOT/'outputs/E4_PRICE_PATH_OBSERVATIONS.parquet',index=False)
    save(pd.concat(curves,ignore_index=True),'outputs/E4_KM_CURVES.csv');save(pd.DataFrame(market),'outputs/E4_MARKET_RESULTS.csv')
    write('outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json',boot)
    mainrun=runs['E4_SOURCE_SUPPORTED_REMEDIATION'];mainco=mainrun['cohort'];maino=mainrun['outcomes']
    save(mainco,'E4_CORRECTED_EVENT_TIMELINE.csv')
    # Full price flags plus explicit reference-use and path-use counts.
    ref=mainco[mainco.outcome_eligible].groupby(['security_id','reference_date']).event_id.agg(';'.join).rename('reference_event_ids')
    pp=prices.merge(ref,left_on=['security_id','date'],right_index=True,how='left')
    used=mainrun['paths'].groupby(['security_id','date']).event_id.nunique().rename('retained_event_path_count') if len(mainrun['paths']) else pd.Series(dtype=int)
    pp=pp.merge(used,left_on=['security_id','date'],right_index=True,how='left');pp['reference_event_ids']=pp.reference_event_ids.fillna('');pp['retained_event_path_count']=pp.retained_event_path_count.fillna(0).astype(int)
    pp.to_parquet(ROOT/'E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet',index=False)
    ev=ev.merge(mainco[['event_id','outcome_eligible','exclusion_reason','reference_date','reference_price','boundary','boundary_event_id']],on='event_id',validate='one_to_one')
    ev['equity_outcome_eligibility']=np.where(ev.outcome_eligible,'ELIGIBLE',ev.exclusion_reason)
    save(ev,'E4_CORRECTED_EVENT_REGISTRY.csv')
    save(ev[['event_id','packet_ids','human_label','human_adjudicator_final_label','original_pipeline_label','underlying_event_validity','disclosure_role','focal_entity','event_instrument','realization_status','materiality_status','evidence_tier','canonical_event_id','equity_outcome_eligibility','reason_code','unresolved_dependencies','source_hash']],'EVENT_CLASSIFICATION_RECONCILIATION.csv')
    save(ev[ev.source_hash.ne('')],'SOURCE_SUPPORTED_CORRECTIONS.csv')
    historical=load_historical();hsummary=read(ROOT/'inputs/FINAL_HUMAN_REFERENCED_RESULTS.csv')
    required=['B0_ORIGINAL_FROZEN','B3_PRICE_VALIDITY_CORRECTED','B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY','H1_HUMAN_DECISIVE_CORRECTIONS']
    historical_summary=hsummary[hsummary.condition.isin(required)].copy()
    save(pd.concat([historical_summary,pd.DataFrame(summaries)],ignore_index=True),'BASELINE_VS_E4_RESULTS.csv')
    # Independent re-summarization of preserved event outcomes, not a rerun of unchanged historical paths.
    checks=[]
    for name in required:
        oo=historical[historical.condition==name];ss=es.summarize(oo);saved=historical_summary[historical_summary.condition==name].iloc[0]
        for key in ['n','securities','km_rec_20','km_rec_40','km_rec_60','km_rec_100','mrl_full_median','rmst100','relapse_rate']:
            actual=ss.get(key,np.nan);expected=float(saved[key]) if saved[key] else np.nan
            checks.append(dict(condition=name,metric=key,saved=expected,recomputed=actual,pass_check=bool(np.isclose(actual,expected,atol=1e-12,rtol=0,equal_nan=True))))
    save(pd.DataFrame(checks),'outputs/HISTORICAL_BASELINE_CONSISTENCY.csv')
    impact=[]
    for name in required:
        hc=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv');hc=hc[hc.condition==name].set_index('event_id')
        ho=historical[historical.condition==name].set_index('event_id');mo=maino.set_index('event_id');mc=mainco.set_index('event_id')
        for eid in sorted(set(ho.index)|set(mo.index)):
            before=eid in ho.index;after=eid in mo.index;matched=before and after
            row=dict(baseline=name,event_id=eid,membership='MATCHED' if matched else 'ADDED' if after else 'REMOVED',direct_reference_change=False,indirect_boundary_change=False,path_change=False)
            if matched:
                row.update(direct_reference_change=not np.isclose(ho.loc[eid,'reference_price'],mo.loc[eid,'reference_price'],atol=1e-12,rtol=0),
                           indirect_boundary_change=pd.to_datetime(hc.loc[eid,'boundary'],errors='coerce')!=pd.to_datetime(mc.loc[eid,'boundary'],errors='coerce') if nonempty_boundary(hc.loc[eid,'boundary']) or nonempty_boundary(mc.loc[eid,'boundary']) else False,
                           path_change=any(not np.isclose(float(ho.loc[eid,k]),float(mo.loc[eid,k]),atol=1e-12,rtol=0,equal_nan=True) for k in ['c_full','mrl_full','duration']),
                           mrl_before=ho.loc[eid,'mrl_full'],mrl_after=mo.loc[eid,'mrl_full'],mrl_delta=mo.loc[eid,'mrl_full']-ho.loc[eid,'mrl_full'],duration_before=ho.loc[eid,'duration'],duration_after=mo.loc[eid,'duration'])
            counter=runs['E4_WITHOUT_BOUNDARIES']['outcomes'].set_index('event_id')
            if matched and eid in counter.index:
                boundary_delta=mo.loc[eid,'mrl_full']-counter.loc[eid,'mrl_full']
                row.update(boundary_counterfactual_mrl=counter.loc[eid,'mrl_full'],indirect_boundary_mrl_delta=boundary_delta,
                           direct_measurement_and_composition_residual_mrl_delta=row['mrl_delta']-boundary_delta,
                           decomposition_status='MATCHED_EVENT_ADDITIVE_PATH_CONTRAST_BOUNDARY_COUNTERFACTUAL')
            else:row['decomposition_status']='COMPOSITION_OR_COUNTERFACTUAL_OUTCOME_INELIGIBLE'
            impact.append(row)
    save(pd.DataFrame(impact),'E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv')
    ident=[]
    for row in summaries:
        if row['condition'] not in CONDITIONS:continue
        for h in es.H:ident.append(dict(condition=row['condition'],estimand=f'Recovery@{h}',identified=row.get(f'km_rec_{h}_identifiable',False),estimate=row.get(f'km_rec_{h}',np.nan),lower_bound=row.get(f'km_rec_{h}_bound_lo',np.nan),upper_bound=row.get(f'km_rec_{h}_bound_hi',np.nan),risk_set=row.get(f'risk_{h}',0),t_max=row.get('km_t_max',np.nan),tail_survival=row.get('km_S_at_t_max',np.nan)))
        ident.append(dict(condition=row['condition'],estimand='RMST100',identified=row.get('rmst100_identifiable',False),estimate=row.get('rmst100',np.nan),lower_bound=row.get('rmst100_bound_lo',np.nan),upper_bound=row.get('rmst100_bound_hi',np.nan),risk_set=row.get('risk_100',0),t_max=row.get('km_t_max',np.nan),tail_survival=row.get('km_S_at_t_max',np.nan)))
    save(pd.DataFrame(ident),'E4_SURVIVAL_IDENTIFIABILITY.csv')
    ab=[];ss=mainrun['summary']
    for name,_,omit in jobs:
        if omit:
            rr=runs[name];oo=rr['outcomes'];ids=set(oo.event_id);mid=set(maino.event_id)
            ab.append(dict(condition=name,removed_gate=omit,**rr['summary'],events_added=len(ids-mid),events_removed=len(mid-ids),mrl_median_delta=rr['summary'].get('mrl_full_median',np.nan)-ss.get('mrl_full_median',np.nan),recovery100_delta=rr['summary'].get('km_rec_100',np.nan)-ss.get('km_rec_100',np.nan)))
    save(pd.DataFrame(ab),'E4_QC_ABLATION_RESULTS.csv')
    write('outputs/RUN_COMPLETION.json',dict(at_utc=utc(),registry_records=len(ev),conditions=len(jobs),outcome_rows=len(fullo),path_observations=len(fullpaths),reviewed_source_artifacts=len(read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')),policy_sha256=sha(ROOT/'config/e4_policy_v1.json')))
    log('E4 financial rebuild complete; evaluation, reconciliation, tests and seal remain.')

if __name__=='__main__':main()
