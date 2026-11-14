"""Future-only H4 execution. Current blank contracts fail closed before data estimation."""
import sys
sys.dont_write_bytecode=True
from common import *
from h4_contract import *
import argparse
import contextlib
EXECUTION_STARTED=False


def main():
    global EXECUTION_STARTED
    ap=argparse.ArgumentParser()
    ap.add_argument('--adjudications',type=Path,default=ROOT/'contracts/FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv')
    ap.add_argument('--registry',type=Path,default=ROOT/'contracts/FINAL_EVENT_REGISTRY_DECISIONS_TEMPLATE.csv')
    ap.add_argument('--policy',type=Path,default=ROOT/'contracts/AUTHOR_INTERPRETATIONS_TEMPLATE.csv')
    ap.add_argument('--attestation',type=Path,default=ROOT/'contracts/ADJUDICATOR_ATTESTATION_TEMPLATE.json')
    ap.add_argument('--execute',action='store_true')
    args=ap.parse_args()
    att=json.loads(args.attestation.read_text(encoding='utf-8'))
    policy=read(args.policy);err,approved=validate_policy(policy,att)
    original=read(ROOT/'outputs/FINAL_ADJUDICATION_SCOPE.csv')
    evidence=read(ROOT/'evidence/ALLOWED_EVIDENCE_HASHES.csv')
    allowed=set(evidence.sha256)
    decisions=read(args.adjudications);reg=read(args.registry)
    err+=validate_packets(decisions,original,allowed,approved)
    originalreg=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv')
    originalreg=originalreg[originalreg.condition.eq('B0_ORIGINAL_FROZEN')]
    pop=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv')
    err+=validate_registry(reg,originalreg,pop,allowed)
    if {'event_id',*FINAL_FIELDS}<=set(decisions) and 'final_registry_action' in reg:
        err+=validate_cross_contracts(decisions,reg)
        if att.get('adjudicator_name') and set(decisions.adjudicator_name)-{att['adjudicator_name']}:err.append('Packet adjudicator name differs from supplied third-party attestation')
    err+=validate_evidence_binding(decisions,reg,evidence)
    if not set(reg.event_id)<=set(originalreg.event_id)|set(decisions.event_id):err.append('New registry identity lacks required third-party packet adjudication')
    known=set(read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv').event_id)
    if not set(reg.event_id)<=known:err.append('Additional records require a versioned evidence and human-review intake before this bounded H4 contract')
    # Exact evidence and frozen policy bytes, not merely supplied hash strings.
    for r in evidence.itertuples():
        if not Path(r.path).is_file() or sha(Path(r.path))!=r.sha256:err.append('Evidence bytes missing/changed: '+r.path)
    for ext in ['yaml','md']:
        frozen=REPO/'paper_outputs/asean_event_recovery_v7_census_closure'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext)
        if sha(frozen)!=sha(ROOT/'inputs'/frozen.name):err.append('Frozen ontology bytes changed')
    for r in read(ROOT/'config/H4_FROZEN_INPUT_CHECKSUMS.csv').itertuples():
        p=REPO/r.path
        if not p.is_file() or sha(p)!=r.sha256:err.append('Historical H4 engine input missing/changed: '+r.path)
    receipt={'status':'NOT_AVAILABLE' if err else 'READY_FOR_EXECUTION','dependency_count':len(err),
             'dependencies':err,'experiments_executed':False,'third_party_identity':'SUPPLIED_ATTESTATION_NOT_MACHINE_IDENTITY_AUTHENTICATION'}
    (ROOT/'outputs/H4_CONTRACT_VALIDATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    if err:
        print(json.dumps({'status':'NOT_AVAILABLE','dependency_count':len(err),'experiments_executed':False}));return 2
    if not args.execute:
        print(json.dumps({'status':'READY_FOR_EXECUTION','experiments_executed':False}));return 0
    from verify_inputs import verify_manifest
    preserved=verify_manifest(OLD,OLD/'SHA256SUMS.txt')
    if not preserved['pass']:raise ValueError('Historical engine release has changed; refuse H4 execution')
    # No path reaches the estimator until real adjudication, policy and registry inputs pass.
    sys.path.insert(0,str(OLD/('vendor313' if sys.version_info[:2]==(3,13) else 'vendor')))
    sys.path.insert(0,str(OLD/'historical_source'))
    from vdq import io,price_qc,pipeline as pl,registry_qc as rq,estimands as es
    params=json.loads((OLD/'historical_source/config/qc_params_v1_1.json').read_text(encoding='utf-8'))
    prices=price_qc.classify(io.panel(),params,price_qc.suspension_evidence(io.population()))
    ctx=pl.build_context(params,prices)
    events=ctx.events.set_index('event_id')
    population=io.population().set_index('event_id_v9')
    new=[]
    for r in reg[~reg.event_id.isin(events.index)].itertuples():
        if r.final_registry_action=='EXCLUDE':continue
        p=population.loc[r.event_id]
        if not io.ENTRY_START<=p.event_date<=io.ENTRY_END:raise ValueError('H4 event outside frozen entry window')
        e={c:'' for c in ctx.events.columns}
        e.update(event_id=r.event_id,security_id=p.security_id,ticker=p.ticker,market=p.market,issuer_name=p.issuer_name,
                 event_date=p.event_date,event_timestamp=p.event_timestamp,timestamp_precision=p.timestamp_precision,
                 headline=p.headline_or_description,source=p.source,family=r.final_family,event_sign='',
                 effective_session=pl.effective_session(p.market,p.event_timestamp,p.timestamp_precision,ctx.calendars[p.market],params['timing_cutoffs_local']),
                 frozen_technical_main=p.security_id in set(prices.security_id),frozen_rights_event=False,
                 frozen_strict_technical=False,frozen_strict_outcome=False)
        new.append(e)
    ev=pd.concat([ctx.events,pd.DataFrame(new)],ignore_index=True)
    rg=reg.set_index('event_id')
    ev['semantic_status']=ev.event_id.map(rg.final_registry_action).map(lambda a:'CONFIRMED_INVALID' if a=='EXCLUDE' else 'FINAL_HUMAN_ADJUDICATED')
    ev['corrected_family']=ev.event_id.map(rg.final_family).map(lambda concept:rq.CONCEPT_TO_FAMILY.get(concept,concept))
    ev['frozen_rights_event']=ev.corrected_family.eq('RIGHTS_OFFERING')
    ev['human_equity_path_eligible']=ev.event_id.map(rg.final_equity_path_eligible)
    ev['final_human_registry_action']=ev.event_id.map(rg.final_registry_action)
    ev['final_human_evidence_sha256']=ev.event_id.map(rg.source_evidence_sha256)
    ev['final_human_approval_name']=ev.event_id.map(rg.human_approval_name)
    ev['semantic_reasons']='FINAL_HUMAN_INPUT_CONTRACT; HISTORICAL_MACHINE_REASON_NOT_USED'
    ev.loc[ev.human_equity_path_eligible.ne('YES'),'frozen_technical_main']=False
    mapping=rg.final_canonical_event_id.to_dict()
    original_canonicalizer=rq.canonicalize
    def adjudicated_canonicalize(frame,pos,par):
        a=frame.copy()
        a['canonical_event_id']=a.event_id.map(mapping)
        if a.canonical_event_id.isna().any() or a.canonical_event_id.eq('').any():raise ValueError('Missing final canonical identity')
        a['group_role']=a.apply(lambda r:'CANONICAL' if r.event_id==r.canonical_event_id else 'DUPLICATE_OR_UPDATE',axis=1)
        a['duplicate_group']='G-'+a.canonical_event_id
        a['canonicalization_rule']='FINAL_HUMAN_CANONICAL_MAP'
        return a
    rq.canonicalize=adjudicated_canonicalize
    EXECUTION_STARTED=True
    try:r=pl.run(pl.Context(ev,prices,ctx.calendars,ctx.session_pos,params),pl.CONDITIONS['B5_INTEGRATED_CORRECTED'])
    finally:rq.canonicalize=original_canonicalizer
    run=ROOT/'future_runs'/('H4_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    run.mkdir(parents=True,exist_ok=False)
    r['cohort'].assign(condition='H4_HUMAN_ADJUDICATED_FINAL').to_csv(run/'H4_EVENT_REGISTRY_AND_TIMELINE.csv',index=False)
    r['outcomes'].assign(condition='H4_HUMAN_ADJUDICATED_FINAL').to_csv(run/'H4_EVENT_LEVEL_OUTCOMES.csv',index=False)
    r['cohort'][r['cohort'].outcome_eligible].to_parquet(run/'H4_OUTCOME_COHORT.parquet',index=False)
    pd.DataFrame([{'condition':'H4_HUMAN_ADJUDICATED_FINAL',**r['summary']}]).to_csv(run/'H4_RESULTS.csv',index=False)
    if len(r['outcomes']):es.km(r['outcomes'].duration,r['outcomes'].recovered).to_csv(run/'H4_KM.csv',index=False)
    # Historical comparisons are copied, not rerun or revised.
    baseline=read(OLD/'FINAL_HUMAN_REFERENCED_RESULTS.csv')
    baseline[baseline.condition.isin(['B0_ORIGINAL_FROZEN','B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY'])].to_csv(run/'HISTORICAL_B0_B5C_COMPARISONS.csv',index=False)
    inputs=[args.adjudications,args.registry,args.policy,args.attestation,ROOT/'evidence/ALLOWED_EVIDENCE_HASHES.csv']
    inputs+=list((ROOT/'scripts').glob('*.py'))
    (run/'INPUT_HASHES.json').write_text(json.dumps({str(p):sha(p) for p in inputs},indent=2),encoding='utf-8')
    receipt.update(status='H4_EXECUTED',experiments_executed=True,workspace=str(run))
    (ROOT/'outputs/H4_CONTRACT_VALIDATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({'status':'H4_EXECUTED','workspace':str(run),'n':r['summary']['n']}));return 0


def guarded_main():
    try:return main()
    except Exception as e:
        receipt={'status':'EXECUTION_FAILED' if EXECUTION_STARTED else 'NOT_AVAILABLE','dependency_count':1,
                 'dependencies':[type(e).__name__+': '+str(e)],'experiments_executed':EXECUTION_STARTED,
                 'error_scope':'No successful H4 claimed; inspect supplied schema/input bytes or incomplete execution'}
        (ROOT/'outputs/H4_CONTRACT_VALIDATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        print(json.dumps(receipt));return 2


if __name__=='__main__':sys.exit(guarded_main())
