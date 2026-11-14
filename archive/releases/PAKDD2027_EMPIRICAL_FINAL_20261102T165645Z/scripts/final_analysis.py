"""Source-linked, common-support and matched-design empirical closeout.

No membership decision in this module reads an outcome. Comparisons consume the
versioned registry and executed paths. Censored durations are never called observed
recovery times. Same-record unsourced matches remain a separate diagnostic scope.
"""
from common import *
from vdq import estimands as es
from vdq.price_qc import CLOCK_CLASSES
from run_e4 import load_historical

MAIN='E4_SOURCE_SUPPORTED_REMEDIATION'
FINAL='FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS'
B0='B0_ORIGINAL_FROZEN'
E4=Path(CFG['baseline_e4'])

def condition_name(name):
    return FINAL if name==MAIN else name.replace('E4_','FINAL_',1)

def number(v):return float(v) if str(v) not in {'','nan','None','NaT'} else np.nan
def date(v):return pd.to_datetime(v,errors='coerce')
def same_date(a,b):return (pd.isna(date(a)) and pd.isna(date(b))) or date(a)==date(b)
def near(a,b):return bool(np.isclose(number(a),number(b),atol=1e-12,rtol=0,equal_nan=True))

def path_equal(a,b,refa,refb):
    return len(a)==len(b) and np.array_equal(a.date.to_numpy(),b.date.to_numpy()) and np.allclose(a.analysis_close.to_numpy(float),b.analysis_close.to_numpy(float),atol=1e-12,rtol=0) and near(refa,refb)

def observed_path(g,eff,boundary,clock=True,corporate=True):
    p=g[g.date>date(eff)]
    if pd.notna(date(boundary)):p=p[p.date<date(boundary)]
    if corporate:
        ca=p[p.validity_class.eq('CORPORATE_ACTION_UNRESOLVED')]
        if len(ca):p=p[p.date<ca.date.iloc[0]]
    if clock:p=p[p.validity_class.isin(CLOCK_CLASSES)]
    return p.sort_values('date').reset_index(drop=True)

def mrl(path,reference):
    return float((path.analysis_close.to_numpy(float)/float(reference)-1).min()) if len(path) else np.nan

def reconstruct_b0(prices,old,co):
    paths=[];checks=[];bysec=dict(tuple(prices.groupby('security_id')))
    for r in old.itertuples():
        c=co.loc[r.event_id];p=observed_path(bysec[r.security_id],c.effective_session,c.boundary,False,False)
        o=es.path_outcome(p.analysis_close.to_numpy(float),float(r.reference_price),20,.95)
        # Core definitions are checked against saved historical bytes, not assumed.
        for k in ['c_full','mrl_full','duration','t_bottom','mrl_20','mrl_40','mrl_60','mrl_100','recovered','relapse','relapse_elig']:
            checks.append(dict(event_id=r.event_id,metric=k,saved=number(getattr(r,k)),reconstructed=number(o[k]),pass_check=near(getattr(r,k),o[k])))
        assert same_date(r.first_date,p.date.iloc[0]) and same_date(r.last_date,p.date.iloc[-1])
        p=p[['date','analysis_close','validity_class']].copy();p['event_id']=r.event_id;p['reference_price']=float(r.reference_price);paths.append(p)
    d=pd.DataFrame(checks);save(d,'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv');assert d.pass_check.all()
    paths=pd.concat(paths,ignore_index=True);paths.to_parquet(ROOT/'outputs/B0_RECONSTRUCTED_PATHS.parquet',index=False)
    return paths

def matched_analysis(ev,old,new,oc,nc,oldpaths,newpaths,prices):
    ei=ev.set_index('event_id');old=old.copy();old['underlying_event_id']=old.event_id.map(ei.underlying_event_id)
    oldgroups=dict(tuple(old.groupby('underlying_event_id')));newgroups=dict(tuple(new.groupby('underlying_event_id')))
    op=dict(tuple(oldpaths.groupby('event_id')));np_=dict(tuple(newpaths.groupby('event_id')));px=dict(tuple(prices.groupby('security_id')))
    rows=[];common=[]
    for u in sorted(set(oldgroups)|set(newgroups)):
        a=oldgroups.get(u);b=newgroups.get(u)
        row=dict(underlying_event_id=u,membership='MATCHED' if a is not None and b is not None else 'ADDED' if b is not None else 'REMOVED',historical_documents=len(a) if a is not None else 0,final_events=len(b) if b is not None else 0)
        if a is None or b is None:
            row.update(historical_event_ids=';'.join(a.event_id) if a is not None else '',final_event_ids=';'.join(b.event_id) if b is not None else '');rows.append(row);continue
        a=a.assign(order=a.event_id.map(ei.event_timestamp)).sort_values(['order','event_id']).iloc[0];b=b.iloc[0]
        r=ei.loc[b.event_id];ar=oc.loc[a.event_id];br=nc.loc[b.event_id]
        pa=op[a.event_id].sort_values('date');pb=np_[b.event_id].sort_values('date')
        source=bool(r.source_event_key and r.underlying_source_hashes)
        scope='SOURCE_LINKED_UNDERLYING_EVENT' if source else 'SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK'
        row.update(match_scope=scope,security_id=b.security_id,market=b.market,ticker=b.ticker,historical_event_id=a.event_id,final_event_id=b.event_id,
            source_event_key=r.source_event_key,source_hashes=r.underlying_source_hashes,evidence_tier=r.evidence_tier,
            original_materiality_status=r.materiality_status,working_membership_validity=r.underlying_event_validity,
            root_replaced=a.event_id!=b.event_id,paths_unchanged=path_equal(pa,pb,a.reference_price,b.reference_price),
            historical_path_n=len(pa),final_path_n=len(pb),historical_mrl=float(a.mrl_full),final_mrl=float(b.mrl_full),paired_mrl_delta=float(b.mrl_full)-float(a.mrl_full),
            historical_duration=float(a.duration),final_duration=float(b.duration),observed_or_censored_duration_delta=float(b.duration)-float(a.duration),
            historical_recovered=truth(a.recovered),final_recovered=truth(b.recovered),historical_censor=a.censor,final_censor=b.censor,
            paired_observed_recovery_time_delta=float(b.duration)-float(a.duration) if truth(a.recovered) and truth(b.recovered) else np.nan,
            reference_changed=not near(a.reference_price,b.reference_price),historical_reference=float(a.reference_price),final_reference=float(b.reference_price),
            historical_reference_class=ar.reference_class,final_reference_class=br.reference_class,
            timing_changed=not same_date(ar.effective_session,br.effective_session),historical_effective_session=ar.effective_session,final_effective_session=br.effective_session,
            boundary_changed=not same_date(ar.boundary,br.boundary),historical_boundary=ar.boundary,final_boundary=br.boundary,
            historical_ineligible_clock_observations=int((~pa.validity_class.isin(CLOCK_CLASSES)).sum()),final_ineligible_clock_observations=int((~pb.validity_class.isin(CLOCK_CLASSES)).sum()))
        # Pair-specific boundary contrast restores this matched historical boundary.
        counter=observed_path(px[b.security_id],br.effective_session,ar.boundary,True,True)
        cm=mrl(counter,b.reference_price)
        row.update(boundary_counterfactual_n=len(counter),boundary_counterfactual_mrl=cm,
            boundary_induced_mrl_delta=float(b.mrl_full)-cm if len(counter) else np.nan,
            other_measurement_mrl_delta=cm-float(a.mrl_full) if len(counter) else np.nan,
            decomposition_scope='FINAL_TIMING_REFERENCE_CLOCK_CA_FIXED; MATCHED_B0_BOUNDARY_RESTORED; RESIDUAL_INCLUDES_TIMING_REFERENCE_CLOCK_INTERACTIONS')
        if date(a.reference_date)<date(br.effective_session):
            row['reference_only_delta_on_final_path']=float(b.mrl_full)-mrl(pb,a.reference_price)
            row['reference_counterfactual_status']='MECHANICAL_FIXED_FINAL_PATH_DIAGNOSTIC_NOT_RETROACTIVE_VALIDATION_OF_OLD_REFERENCE'
        else:row['reference_counterfactual_status']='NOT_APPLICABLE_OLD_REFERENCE_IS_NOT_PRE_FINAL_EVENT'
        raw=observed_path(px[b.security_id],br.effective_session,br.boundary,False,True)
        row['clock_only_delta_on_final_window']=float(b.mrl_full)-mrl(raw,b.reference_price)
        rows.append(row)
        designs=[('EQUAL_VALID_CLOCK_PREFIX',min(len(pa),len(pb))),('IDENTICAL_CALENDAR_INTERSECTION',None)]+[(f'COMPLETE_COMMON_HORIZON_{h}',h) for h in es.H]
        for design,h in designs:
            available=True
            if design=='IDENTICAL_CALENDAR_INTERSECTION':
                dates=set(pa.date)&set(pb.date);aa=pa[pa.date.isin(dates)].sort_values('date');bb=pb[pb.date.isin(dates)].sort_values('date')
            elif len(pa)<h or len(pb)<h:available=False;aa=pa.iloc[:0];bb=pb.iloc[:0]
            else:aa=pa.iloc[:h];bb=pb.iloc[:h]
            available=available and len(aa)>0 and len(aa)==len(bb)
            common.append(dict(underlying_event_id=u,match_scope=scope,security_id=b.security_id,ticker=b.ticker,design=design,
                supported=available,common_n=len(aa) if available else 0,historical_available_n=len(pa),final_available_n=len(pb),
                historical_event_id=a.event_id,final_event_id=b.event_id,
                historical_common_mrl=mrl(aa,a.reference_price) if available else np.nan,final_common_mrl=mrl(bb,b.reference_price) if available else np.nan,
                paired_common_mrl_delta=mrl(bb,b.reference_price)-mrl(aa,a.reference_price) if available else np.nan,
                first_common_date=aa.date.iloc[0] if available and design=='IDENTICAL_CALENDAR_INTERSECTION' else '',
                last_common_date=aa.date.iloc[-1] if available and design=='IDENTICAL_CALENDAR_INTERSECTION' else '',
                historical_recovery_within_window=bool((aa.analysis_close>=float(a.reference_price)).any()) if available else '',
                final_recovery_within_window=bool((bb.analysis_close>=float(b.reference_price)).any()) if available else '',
                estimand='MINIMUM_RETURN_ON_IDENTICAL_DATES_WITH_OWN_PRE_EVENT_ANCHORS' if design=='IDENTICAL_CALENDAR_INTERSECTION' else 'MINIMUM_RETURN_ON_EQUAL_VALID_OBSERVATION_PREFIX; CALENDAR_DATES_MAY_DIFFER',
                limitation='Observed-window conditional comparison; complete-horizon selection is not population inference; calendar-intersection recovery is not time from the event'))
    matched=pd.DataFrame(rows);save(matched,'MATCHED_EVENT_COMPARISON.csv');common=pd.DataFrame(common);save(common,'COMMON_SUPPORT_ANALYSIS.csv')
    summary=[]
    for scope,g in matched[matched.membership=='MATCHED'].groupby('match_scope'):
        rec=g[g.historical_recovered & g.final_recovered]
        unchanged=g.paths_unchanged.map(truth)
        summary.append(dict(match_scope=scope,n=len(g),securities=g.security_id.nunique(),unchanged_paths=int(unchanged.sum()),changed_paths=int((~unchanged).sum()),root_replacements=int(g.root_replaced.map(truth).sum()),mean_paired_mrl_delta=g.paired_mrl_delta.mean(),median_paired_mrl_delta=g.paired_mrl_delta.median(),both_observed_recoveries=len(rec),mean_observed_recovery_time_delta=rec.paired_observed_recovery_time_delta.mean(),median_observed_recovery_time_delta=rec.paired_observed_recovery_time_delta.median(),boundary_decomposition_n=int(g.boundary_induced_mrl_delta.notna().sum()),mean_boundary_induced_mrl_delta=g.boundary_induced_mrl_delta.mean(),reference_changes=int(g.reference_changed.map(truth).sum()),timing_changes=int(g.timing_changed.map(truth).sum()),boundary_changes=int(g.boundary_changed.map(truth).sum())))
    save(pd.DataFrame(summary),'outputs/MATCHED_COMPARISON_SUMMARY.csv')
    cs=[]
    for (scope,design),g in common.groupby(['match_scope','design']):
        z=g[g.supported];cs.append(dict(match_scope=scope,design=design,matched_pairs=len(g),supported_pairs=len(z),securities=z.security_id.nunique(),mean_paired_common_mrl_delta=z.paired_common_mrl_delta.mean(),median_paired_common_mrl_delta=z.paired_common_mrl_delta.median(),median_common_observations=z.common_n.median(),estimate_status='COMPLETE_WITH_DOCUMENTED_LIMITATIONS' if len(z) else 'NOT_ESTABLISHED'))
    save(pd.DataFrame(cs),'outputs/COMMON_SUPPORT_SUMMARY.csv')
    primary=matched[(matched.membership=='MATCHED') & matched.match_scope.eq('SOURCE_LINKED_UNDERLYING_EVENT')]
    policy=json.loads((ROOT/'config/final_analysis_v1.json').read_text());rng=np.random.default_rng(policy['cluster_bootstrap_seed']);groups=dict(tuple(primary.groupby('security_id')));secs=list(groups);samples=[]
    for _ in range(policy['cluster_bootstrap_reps']):
        draw=pd.concat([groups[s] for s in rng.choice(secs,len(secs),replace=True)]) if secs else primary
        samples.append(dict(mean=draw.paired_mrl_delta.mean(),median=draw.paired_mrl_delta.median()))
    write('outputs/PAIRED_SECURITY_BOOTSTRAP.json',dict(seed=policy['cluster_bootstrap_seed'],reps=len(samples),pairs=len(primary),security_clusters=len(secs),scope='EXPLORATORY_DESCRIPTIVE_CLUSTER_INTERVALS_CONDITIONAL_ON_SOURCE_LINKED_WORKING_COHORT; NO_SIGNIFICANCE_CLAIM',mean_delta_ci=np.nanpercentile([d['mean'] for d in samples],[2.5,97.5]).tolist() if secs else [],median_delta_ci=np.nanpercentile([d['median'] for d in samples],[2.5,97.5]).tolist() if secs else []))
    return matched

def survival_analysis(old,new):
    policy=json.loads((ROOT/'config/final_analysis_v1.json').read_text());hs=sorted(set(policy['horizons']+policy['diagnostic_horizons']));rows=[];curves=[];boots=[]
    for name,o in [(B0,old),(FINAL,new)]:
        c=es.km(o.duration,o.recovered);cc=c.copy();cc['condition']=name;curves.append(cc)
        floor=max(policy['support_floor_at_horizon'],int(np.ceil(policy['support_fraction_at_horizon']*len(o))))
        for h in hs:
            at=o[o.duration>=h];ok=es.identifiable(c,h);tm=float(c.time.iloc[-1]);S=float(c.S.iloc[-1]);rm=es.rmst(c,h) if ok else np.nan
            meaningful=ok and len(at)>=floor and at.security_id.nunique()>=policy['support_distinct_securities_at_horizon']
            rows.append(dict(condition=name,horizon=h,primary_prespecified_horizon=h in policy['horizons'],n=len(o),securities=o.security_id.nunique(),recurrent_securities=int((o.groupby('security_id').size()>1).sum()),
                at_risk_start=len(at),at_risk_security_clusters=at.security_id.nunique(),recovered_before=int((o.recovered & (o.duration<h)).sum()),recoveries_at_horizon=int((o.recovered & (o.duration==h)).sum()),recoveries_by_horizon=int((o.recovered & (o.duration<=h)).sum()),censored_before=int((~o.recovered & (o.duration<h)).sum()),censored_at_horizon=int((~o.recovered & (o.duration==h)).sum()),
                identified=ok,recovery=1-es.s_at(c,h) if ok else np.nan,recovery_bound_lower=1-es.s_at(c,h) if ok else 1-S,recovery_bound_upper=1-es.s_at(c,h) if ok else 1.,rmst_h=rm,rmst_bound_lower=rm if ok else es.rmst(c,tm),rmst_bound_upper=rm if ok else es.rmst(c,tm)+S*(h-tm),t_max=tm,tail_survival=S,minimum_risk_floor=floor,minimum_security_floor=policy['support_distinct_securities_at_horizon'],presentation_support=meaningful,precision_status='SUPPORT_CRITERION_MET_NOT_A_PRECISION_GUARANTEE' if meaningful else 'SPARSE_RISK_SET_SECONDARY_DIAGNOSTIC_ONLY'))
        # Shorter-horizon cluster bootstrap; nonidentified draws remain explicit.
        rng=np.random.default_rng(policy['cluster_bootstrap_seed']);groups=dict(tuple(o.groupby('security_id')));secs=list(groups);draws={h:[] for h in [20,100]}
        for _ in range(policy['cluster_bootstrap_reps']):
            d=pd.concat([groups[s] for s in rng.choice(secs,len(secs),replace=True)]);k=es.km(d.duration,d.recovered)
            for h in draws:
                draws[h].append((1-es.s_at(k,h),es.rmst(k,h)) if es.identifiable(k,h) else None)
        for h,dd in draws.items():
            good=[x for x in dd if x is not None]
            boots.append(dict(condition=name,horizon=h,reps=len(dd),identified_draws=len(good),nonidentified_draws=len(dd)-len(good),security_clusters=len(secs),recovery_conditional_ci=np.percentile([x[0] for x in good],[2.5,97.5]).tolist() if good else [],rmst_conditional_ci=np.percentile([x[1] for x in good],[2.5,97.5]).tolist() if good else [],interpretation='EXPLORATORY_SECURITY_CLUSTER_BOOTSTRAP; IDENTIFIED_DRAWS_ONLY_INTERVALS_NOT_UNCONDITIONAL_COVERAGE; NO_SEMANTIC_ACCURACY_OR_INDEPENDENT_CENSORING_GUARANTEE'))
    d=pd.DataFrame(rows);save(d,'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv');save(pd.concat(curves),'outputs/FINAL_KM_CURVES.csv');write('outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json',boots)
    common=[]
    for h in policy['horizons']:
        g=d[d.horizon==h];common.append(h) if len(g)==2 and g.presentation_support.all() else None
    write('outputs/HEADLINE_ESTIMAND_DECISION.json',dict(policy_sha256=sha(ROOT/'config/final_analysis_v1.json'),prespecified_horizons=policy['horizons'],eligible_common_primary_horizons=common,largest_defensible_primary_horizon=max(common) if common else None,primary_downstream_demonstration='MATCHED_AND_COMMON_SUPPORT_MRL_AND_MEASUREMENT_PROPAGATION' if not common else 'MRL_AND_SUPPORTED_RECOVERY',secondary_shorter_rmst_horizon=20,reason='Risk-set and security-cluster support thresholds precede outcome execution; mathematical identification alone does not establish precision. No favorable recovery percentage selects the headline.'))

def ablations(ev,outs,paths,co):
    base=outs[outs.condition==MAIN].set_index('event_id');bp=dict(tuple(paths[paths.condition==MAIN].groupby('event_id')));bc=co[co.condition==MAIN].set_index('event_id');ei=ev.set_index('event_id');rows=[];detail=[]
    for name,g in outs[outs.condition.str.startswith('E4_WITHOUT_')].groupby('condition'):
        a=g.set_index('event_id');ap=dict(tuple(paths[paths.condition==name].groupby('event_id')));ac=co[co.condition==name].set_index('event_id');shared=sorted(set(base.index)&set(a.index));delta=[];changed=0;changed_censor=0;changed_bound=0;sourcepairs=0
        for eid in shared:
            r=base.loc[eid];s=a.loc[eid];different=not path_equal(bp[eid],ap[eid],r.reference_price,s.reference_price);changed+=different;changed_censor+=r.censor!=s.censor;changed_bound+=not same_date(bc.loc[eid,'boundary'],ac.loc[eid,'boundary']);delta.append(float(s.mrl_full)-float(r.mrl_full));sourcepairs+=bool(ei.loc[eid,'source_event_key'])
            detail.append(dict(condition=condition_name(name),event_id=eid,source_event_key=ei.loc[eid,'source_event_key'],path_changed=different,reference_changed=not near(r.reference_price,s.reference_price),boundary_changed=not same_date(bc.loc[eid,'boundary'],ac.loc[eid,'boundary']),censor_changed=r.censor!=s.censor,main_mrl=float(r.mrl_full),ablated_mrl=float(s.mrl_full),paired_mrl_delta=float(s.mrl_full)-float(r.mrl_full),main_path_n=int(r.c_full),ablated_path_n=int(s.c_full)))
        added=set(a.index)-set(base.index);removed=set(base.index)-set(a.index);s=es.summarize(g);main_s=es.summarize(base.reset_index());gate=name.removeprefix('E4_WITHOUT_').lower()
        reintroduced=ev[ev.event_id.isin(added)];known_noninitial=reintroduced.source_hash.ne('')&reintroduced.disclosure_role.ne('INITIAL_DISCLOSURE')
        rows.append(dict(condition=condition_name(name),removed_gate=gate,**s,events_added=len(added),events_removed=len(removed),added_event_ids=';'.join(sorted(added)),removed_event_ids=';'.join(sorted(removed)),matched_records=len(shared),matched_source_linked_records=sourcepairs,changed_matched_paths=changed,changed_matched_censoring=changed_censor,changed_matched_boundaries=changed_bound,mean_paired_mrl_delta=float(np.mean(delta)) if delta else np.nan,median_paired_mrl_delta=float(np.median(delta)) if delta else np.nan,aggregate_mrl_median_delta=s['mrl_full_median']-main_s['mrl_full_median'],recovery20_delta=s['km_rec_20']-main_s['km_rec_20'],recovery100_delta=s['km_rec_100']-main_s['km_rec_100'],source_documented_noninitial_records_readmitted=int(known_noninitial.sum()),clear_metadata_or_source_invalid_records_readmitted=int(reintroduced.underlying_event_validity.eq('NOT_ELIGIBLE').sum()),interaction='Intake universe held fixed; semantic removal may change canonical root and boundary. Canonical removal admits document stages. These are interacting gate contrasts, not additive independent accuracy contributions.'))
    save(pd.DataFrame(rows),'FINAL_QC_ABLATIONS.csv');save(pd.DataFrame(detail),'outputs/ABLATION_MATCHED_PATH_DETAILS.csv')

def main():
    (ROOT/'outputs').mkdir(exist_ok=True)
    ev=read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv');co=pd.read_parquet(ROOT/'E4_CORRECTED_OUTCOME_COHORT.parquet');outs=pd.read_csv(ROOT/'E4_EVENT_LEVEL_OUTCOMES.csv');paths=pd.read_parquet(ROOT/'outputs/E4_PRICE_PATH_OBSERVATIONS.parquet');prices=pd.read_parquet(ROOT/'E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet')
    for column in ['recovered','relapse','relapse_elig']:outs[column]=outs[column].map(truth)
    outs['censor']=outs.censor.fillna('')
    historical=load_historical();old=historical[historical.condition==B0].copy();old['censor']=old.censor.fillna('');new=outs[outs.condition==MAIN].copy()
    oc=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv');oc=oc[oc.condition==B0].set_index('event_id');nc=co[co.condition==MAIN].set_index('event_id')
    oldpaths=reconstruct_b0(prices,old,oc)
    mainpaths=paths[paths.condition==MAIN];matched=matched_analysis(ev,old,new,oc,nc,oldpaths,mainpaths,prices)
    survival_analysis(old,new);ablations(ev,outs,paths,co)
    save(ev,'FINAL_EVENT_REGISTRY.csv');save(co[co.condition==MAIN],'FINAL_EVENT_TIMELINE.csv')
    normalized=co.copy();normalized['engine_condition']=normalized.condition;normalized['condition']=normalized.condition.map(condition_name);normalized.to_parquet(ROOT/'FINAL_ANALYTICAL_COHORT.parquet',index=False)
    normalized=outs.copy();normalized['engine_condition']=normalized.condition;normalized['condition']=normalized.condition.map(condition_name);save(normalized,'FINAL_EVENT_LEVEL_OUTCOMES.csv')
    comparison=[]
    for name,o,c in [(B0,old,oc),('SEALED_E4_BEFORE_FINALIZATION',pd.read_csv(E4/'E4_EVENT_LEVEL_OUTCOMES.csv').query('condition==@MAIN'),read(E4/'E4_CORRECTED_EVENT_TIMELINE.csv').set_index('event_id'))]+[(condition_name(name),g,co[co.condition==name].set_index('event_id')) for name,g in outs.groupby('condition')]:
        o=o.copy()
        for k in ['recovered','relapse','relapse_elig']:o[k]=o[k].map(truth)
        o['censor']=o.censor.fillna('');s=es.summarize(o);eligible=c.loc[o.event_id];validref=eligible.reference_class.isin(CLOCK_CLASSES)&pd.to_numeric(eligible.reference_staleness_sessions,errors='coerce').le(5)
        comparison.append(dict(condition=name,**s,valid_reference_n=int(validref.sum()),reference_denominator=len(o),interpretation='DESCRIPTIVE_COHORT_CONTRAST; DIFFERENT_COMPOSITION_NOT_PAIRED_CAUSAL_EFFECT'))
    save(pd.DataFrame(comparison),'BASELINE_VS_FINAL.csv')
    composition=[]
    for condition,o in [(B0,old),(FINAL,new)]:
        for field in ['family','market','censor']:
            for level,n in o.groupby(field,dropna=False).size().items():composition.append(dict(condition=condition,dimension=field,level=level if level else 'RECOVERED_NOT_CENSORED',n=int(n),denominator=len(o)))
    save(pd.DataFrame(composition),'outputs/COHORT_COMPOSITION.csv')
    # Correction ledger is an additive comparison to immutable E4, never an edit of it.
    before=read(E4/'E4_CORRECTED_EVENT_REGISTRY.csv').set_index('event_id');ledger=[]
    fields=['underlying_event_validity','disclosure_role','focal_entity','event_instrument','realization_status','evidence_tier','canonical_event_id','effective_session','outcome_eligible','reason_code','source_hash']
    for r in ev.to_dict('records'):
        a=before.loc[r['event_id']];changed=[f for f in fields if str(a[f])!=str(r[f])]
        if changed:
            ledger.append(dict(event_id=r['event_id'],packet_ids=r['packet_ids'],changed_fields=';'.join(changed),before=json.dumps({f:str(a[f]) for f in changed},ensure_ascii=False),after=json.dumps({f:str(r[f]) for f in changed},ensure_ascii=False),reason_code=r['reason_code'],source_hash=r['source_hash'],source_metadata_authority='Frozen official disclosure metadata' if not r['source_hash'] else 'Captured primary original/context with explicit provenance',code_sha256=sha(ROOT/'scripts/e4_registry.py'),working_policy_sha256=sha(ROOT/'config/e4_policy_v1.json'),genuine_human_final_decision=''))
    save(pd.DataFrame(ledger),'FINAL_CORRECTION_LEDGER.csv')
    docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv');ei=ev.set_index('event_id');lineage=[]
    for d in docs.itertuples():
        for eid in d.event_ids.split(';'):
            r=ei.loc[eid];lineage.append(dict(event_id=eid,underlying_event_id=r.underlying_event_id,canonical_event_id=r.canonical_event_id,packet_ids=r.packet_ids,document_sha256=d.sha256,document_path=d.path,source_url=d.source_urls,source_publication_date=getattr(d,'source_publication_date',''),captured_at_utc=d.captured_at_utc,origin=d.origin,source_identity_check=d.source_identity_check,pages=d.pages,facts=d.facts,source_stage=d.stage,implemented_role=r.disclosure_role,evidence_tier=r.evidence_tier,final_outcome_eligible=r.outcome_eligible,exact_packet_original=r.source_original_document_available))
    save(pd.DataFrame(lineage),'SOURCE_TO_EVENT_LINEAGE.csv')
    write('outputs/FINAL_ANALYSIS_EXECUTION.json',dict(at_utc=utc(),final_outcomes=len(new),securities=new.security_id.nunique(),registry_records=len(ev),matched_source_linked=int(((matched.membership=='MATCHED')&matched.match_scope.eq('SOURCE_LINKED_UNDERLYING_EVENT')).sum()),historical_path_checks=len(read(ROOT/'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv')),ablation_conditions=6,policy_sha256=sha(ROOT/'config/final_analysis_v1.json')))
    log('Final paired, common-support, survival, ablation and lineage calculations executed.')

if __name__=='__main__':main()
