from common import *
from e4_registry import fact_decision,pair_match,q5_graph,UnionFind,select_members,family_for
from evaluate_e4 import sample_targets
from e4_measure import boundaries
from vdq import estimands as es, pipeline, price_qc
import pytest

@pytest.fixture(scope='module')
def registry():return read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv')

@pytest.fixture(scope='module')
def cohort():return pd.read_parquet(ROOT/'E4_CORRECTED_OUTCOME_COHORT.parquet')

@pytest.fixture(scope='module')
def paths():return pd.read_parquet(ROOT/'outputs/E4_PRICE_PATH_OBSERVATIONS.parquet')

def test_source_document_bytes_and_mapping(registry):
    docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv');assert len(docs)>=92 and docs.sha256.is_unique
    for d in docs.itertuples():
        assert sha(ROOT/d.path)==d.sha256
        assert set(d.event_ids.split(';'))<=set(registry.event_id)
        assert d.facts and d.pages and d.method and d.source_urls
    assert registry.event_id.is_unique

def test_all_original_recovered_documents_reviewed():
    prior=read(ROOT/'evidence/DOCUMENT_MANIFEST.csv');d=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    assert len(prior)==86 and set(prior.sha256)<=set(d.sha256)
    assert len(list((ROOT/'evidence/pages').glob('CONTACT_SCANNED_*.jpg')))==19
    assert d[d.sha256.str.startswith(('58b9d9c4dd81','c463542e764f'))].text_reliability.eq('GARBLED_TEXT_USE_VISUAL_PAGE').all()

def test_no_human_label_fabrication(registry):
    assert registry.human_adjudicator_final_label.eq('').all()
    assert sha(ROOT/'inputs/label.xlsx')=='21793f45f759f70064f06eb7b32ad6ed22add8bd6d6c6e52a35d24bc91ff43eb'
    l=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    assert len(l)==294 and l[q(1)].value_counts().to_dict()=={'NO':229,'UNSURE':61,'YES':4}
    for r in registry.itertuples():assert r.human_label==';'.join(sorted(set(l[l.event_id==r.event_id].human_consensus)))

@pytest.mark.parametrize('a,b',[('',''),('', 'X'),('X',''),(None,None),(np.nan,'X'),('nan','')])
def test_missing_pair_not_matching(a,b):assert pair_match(a,b)=='NOT_APPLICABLE'

def test_reciprocal_q5_and_transitivity():
    l=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv');edges,groups=q5_graph(l)
    assert edges.target_exists.all() and not edges.self_link.any() and edges.reciprocal.all()
    for r in edges.itertuples():assert groups[r.packet_id]==groups[r.reference_packet_id]
    u=UnionFind(['a','b','c','d']);u.union('a','b');u.union('b','c');assert u.find('a')==u.find('c') and u.find('a')!=u.find('d')

def fact(stage,materiality='EXPLICIT_LEGAL_CONTROL_CHANGE',instrument='ORDINARY_SHARES'):
    return dict(stage=stage,materiality=materiality,focal='ISSUER',instrument=instrument,event_key='SYNTHETIC_TEST_EVENT',unresolved='',earlier_source='')

def test_proposals_and_petitions_never_qualify_as_realized():
    for s in ['PETITION_PENDING_REHABILITATION_EXIT','CONDITIONAL_SHAREHOLDER_PROPOSAL','BOARD_APPROVED_TRANSACTION_PLAN']:
        d=fact_decision(fact(s));assert d['underlying_event_validity']=='UNRESOLVED' and not d['source_qualifying_record']
        assert d['disclosure_role'] in {'PETITION','PROPOSAL'}

def test_followup_validity_separate_from_role():
    d=fact_decision(fact('OUTCOME_NOTICE','DOCUMENTED_CONTROL_ACQUISITION'))
    assert d['underlying_event_validity']=='VALID' and d['disclosure_role']=='OUTCOME_NOTICE' and not d['source_qualifying_record']

def test_materiality_not_invented_from_amount():
    d=fact_decision(fact('SANCTION_RECEIVED','UNDETERMINED','ISSUER_TAX_EXPOSURE'))
    assert d['underlying_event_validity']=='UNRESOLVED' and not d['strict_source_confirmed']
    p=json.loads((ROOT/'config/e4_policy_v1.json').read_text());assert 'No new universal numerical cutoff' in p['materiality']

def test_completion_only_never_retains_uncompleted_signed_commitment():
    d=pd.DataFrame([dict(event_id='SYNTHETIC_AGREEMENT',original_registry_member=False,underlying_event_validity='VALID',source_qualifying_record=True,
        strict_source_confirmed=False,source_hash='SYNTHETIC_SOURCE',group_has_baseline=False,realization_status='DEFINITIVE_CONDITIONAL_MERGER_AGREEMENT',
        underlying_event_id='SYNTHETIC_TRANSACTION',event_timestamp='2024-01-02T12:00:00+07:00',materiality_status='EXPLICIT_MAJOR_CORPORATE_CONTROL_CHANGE',canonical_event_id='SYNTHETIC_AGREEMENT')])
    assert select_members(d,'MAIN').tolist()==[True]
    assert select_members(d,'COMPLETION_ONLY').tolist()==[False]
    done=d.iloc[0].copy();done['event_id']='SYNTHETIC_COMPLETION';done['realization_status']='COMPLETED_MERGER_RESULT';done['source_qualifying_record']=False;done['event_timestamp']='2024-02-01T12:00:00+07:00'
    d=pd.concat([d,pd.DataFrame([done])],ignore_index=True)
    assert select_members(d,'COMPLETION_ONLY').tolist()==[False,True]

def test_instruments_and_missing_prices_independent(registry):
    g=registry[registry.realization_status=='REALIZED_ISSUER_CREDIT_RATING_UPGRADE']
    assert len(g)>=2 and g.underlying_event_validity.eq('VALID').all() and g.event_instrument.eq('ISSUER_CREDIT_AND_DEBENTURES').all()
    assert g.equity_outcome_eligibility.eq('NO_PERMITTED_PRICE_SERIES').any()
    f=registry[registry.realization_status=='ISSUER_CASH_RIGHTS_IMPLEMENTATION'];assert len(f)>0 and f.underlying_event_validity.eq('VALID').all()

def test_unresolved_baseline_is_visible(registry):
    main=registry[registry.outcome_eligible.map(truth)]
    unresolved=main[main.underlying_event_validity=='UNRESOLVED'];assert len(unresolved)>0
    assert unresolved.evidence_tier.eq('UNRESOLVED').all()
    assert not main.realization_status.str.contains('PROPOSAL|PETITION_PENDING').any()

def test_primary_creator_intake_identity_timing_and_sample_boundary(registry):
    d=read(ROOT/'evidence/ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv');assert len(d)==6
    for r in d.itertuples():
        assert r.event_id_v9=='E4PUB-'+r.source_document_sha256[:20]
        assert r.original_disclosure_id.startswith(('https://www.pefindo.com/download/','https://www.indocement.co.id/'))
        assert r.timestamp_precision=='DATE_ONLY'
    x=registry[registry.event_id.isin(d.event_id_v9)]
    assert x.human_label.eq('').all() and x.packet_ids.eq('').all()
    assert x.sampling_frame_membership.eq('OUTSIDE_ORIGINAL_EXCHANGE_DISCLOSURE_FRAME').all()
    upgrade=x[x.realization_status=='REALIZED_ISSUER_CREDIT_RATING_UPGRADE'];assert len(upgrade)==1
    assert upgrade.event_date.iloc[0]=='2024-08-14' and upgrade.effective_session.iloc[0][:10]=='2024-08-15'
    assert upgrade.strict_source_confirmed.map(truth).all()

def test_source_family_follows_actual_subject_not_generic_title():
    for stage,family in [('ROUTINE_OWN_BOND_CASH_TENDER_LAUNCH','DEBT_FINANCING'),('BOND_INVESTMENT_APPROVAL','INVESTMENT_OTHER_ISSUER'),('VOLUNTARY_SOLVENT_SUBSIDIARY_DISSOLUTION','SUBSIDIARY_ADMINISTRATION'),('TRADING_RESUMPTION_REQUEST','TRADING_RESUMPTION')]:
        assert family_for(fact(stage),'INCORRECT_GENERIC_MERGER_OR_DISTRESS')==family

def test_primary_false_exclusion_targets_do_not_count_preexisting_or_followup_events():
    d=pd.DataFrame([dict(underlying_event_validity=v,disclosure_role=r,source_qualifying_record=q,underlying_first_public_entry_status=t) for v,r,q,t in [
        ('VALID','FOLLOW_UP',False,'OUTSIDE_ENTRY_WINDOW'),('VALID','OUTCOME_NOTICE',False,'IN_ENTRY_WINDOW_UNDER_WORKING_EVENT_UNIT'),
        ('UNRESOLVED','PROPOSAL',False,'UNRESOLVED_INITIAL_CHRONOLOGY'),('UNRESOLVED','UNRESOLVED',True,'UNRESOLVED_INITIAL_CHRONOLOGY'),
        ('VALID','INITIAL_DISCLOSURE',True,'IN_ENTRY_WINDOW_UNDER_WORKING_EVENT_UNIT')]])
    x=sample_targets(d)
    assert x.qualifying_disclosure_lower.tolist()==[0,0,0,0,1]
    assert x.qualifying_disclosure_upper.tolist()==[0,0,0,1,1]
    assert x.documents_about_qualifying_underlying_lower.tolist()==[1,1,0,0,1]

def test_later_authorization_does_not_retroactively_realize_proposal(registry):
    x=registry[registry.source_event_key=='INTP_TREASURY_CAPITAL_REDUCTION_2026']
    assert len(x)==2
    proposal=x[x.event_date=='2026-04-14'];later=x[x.event_date=='2026-05-21']
    assert proposal.disclosure_role.eq('PROPOSAL').all() and not proposal.source_qualifying_record.map(truth).any()
    assert later.realization_status.eq('FORMAL_CAPITAL_REDUCTION_DECISION').all()
    assert later.underlying_event_validity.eq('UNRESOLVED').all()
    assert later.effective_session.iloc[0][:10]=='2026-05-22'

def test_source_case_identity_not_same_session(registry):
    cases=registry[registry.source_event_key.str.startswith('TPIPL_CASE')]
    for _,g in cases.groupby(['security_id','effective_session']):
        if g.source_event_key.nunique()>1:assert g.underlying_event_id.nunique()==g.source_event_key.nunique()

def test_boundaries_strictly_later_and_rebuilt(cohort):
    main=cohort[cohort.condition=='E4_SOURCE_SUPPORTED_REMEDIATION'];act=main[main.active]
    for r in act.itertuples():
        later=act[(act.security_id==r.security_id)&(act.effective_session>r.effective_session)].effective_session
        if len(later):assert r.boundary==later.min()
        else:assert pd.isna(r.boundary)

def test_effective_session_close_and_date_only():
    cal=pd.DatetimeIndex(['2026-01-02','2026-01-05','2026-01-06']);cut={'Thailand':['Asia/Bangkok','16:30']}
    assert pipeline.effective_session('Thailand','2026-01-02T16:30:00+07:00','SECOND',cal,cut)==cal[0]
    assert pipeline.effective_session('Thailand','2026-01-02T16:30:01+07:00','SECOND',cal,cut)==cal[1]
    assert pipeline.effective_session('Thailand','2026-01-02','DATE_ONLY',cal,cut)==cal[1]

def test_valid_reference_and_observation_clock(cohort,paths):
    main=cohort[(cohort.condition=='E4_SOURCE_SUPPORTED_REMEDIATION')&cohort.outcome_eligible]
    assert (main.reference_date<main.effective_session).all()
    assert main.reference_class.isin(price_qc.CLOCK_CLASSES).all() and (main.reference_staleness_sessions<=5).all()
    p=paths[paths.condition=='E4_SOURCE_SUPPORTED_REMEDIATION']
    assert p.validity_class.isin(price_qc.CLOCK_CLASSES).all() and (p.date>p.effective_session).all()
    assert (p[p.boundary.notna()].date<p[p.boundary.notna()].boundary).all()
    assert not main.rights_event.any()
    for r in main[main.discontinuity_date.notna()].itertuples():assert p[p.event_id==r.event_id].date.max()<r.discontinuity_date

def test_independent_event_outcome_reproduction(paths):
    o=read(ROOT/'E4_EVENT_LEVEL_OUTCOMES.csv').set_index(['condition','event_id'])
    for key,g in paths.groupby(['condition','event_id']):
        g=g.sort_values('clock_index');r=o.loc[key];x=g.analysis_close.to_numpy(float);ref=float(g.reference_price.iloc[0]);relative=x/ref-1
        assert len(x)==int(r.c_full)
        assert np.isclose(relative.min(),float(r.mrl_full),atol=1e-12,rtol=0)
        assert int(np.argmin(relative))+1==int(r.t_bottom)
        hit=np.flatnonzero(x>=ref);assert truth(r.recovered)==bool(len(hit))
        assert int(r.duration)==(int(hit[0])+1 if len(hit) else len(x))
        for h in es.H:
            assert np.isclose(float(r[f'mrl_{h}']),relative[:h].min(),atol=1e-12,rtol=0)
            if len(x)>=h:assert np.isclose(float(r[f'mrl_{h}_full_horizon']),relative[:h].min(),atol=1e-12,rtol=0)
            else:assert r[f'mrl_{h}_full_horizon']==''

def test_km_ties_risk_sets_and_no_tail_extrapolation():
    c=es.km([1,1,3],[True,False,False]);assert c.n_risk.tolist()==[3,1] and c.events.tolist()==[1,0] and c.censored.tolist()==[1,1]
    assert np.isclose(c.S.iloc[-1],2/3) and not es.identifiable(c,4) and es.identifiable(c,3)
    assert es.rmst(c,3)==pytest.approx(1+2*2/3)
    dead=es.km([1,2],[True,True]);assert es.identifiable(dead,100) and es.rmst(dead,100)==pytest.approx(1.5)
    t=read(ROOT/'E4_SURVIVAL_IDENTIFIABILITY.csv');u=t[~t.identified.map(truth)];assert len(u)>0 and u.estimate.eq('').all()
    assert (pd.to_numeric(u.lower_bound)<=pd.to_numeric(u.upper_bound)).all()

def test_probability_weights_and_nonprobability_separation():
    d=read(ROOT/'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv');assert len(d)==176 and d.event_id.is_unique
    for _,g in d.groupby(['market','stratum']):
        n=int(g.sample_n.iloc[0]);N=int(g.population_n.iloc[0]);assert len(g)==n
        assert np.allclose(g.sampling_weight.astype(float),N/n,atol=1e-12,rtol=0)
        assert np.allclose(g.inclusion_probability.astype(float),n/N,atol=1e-12,rtol=0)
    f=read(ROOT/'outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv');assert len(f)==66 and f.sampling_weight.eq('NOT_APPLICABLE_NONPROBABILITY').all()
    fresh=read(ROOT/'outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv');assert len(fresh)==48 and fresh.event_id.is_unique and not set(fresh.event_id)&(set(d.event_id)|set(f.record_id))
    assert fresh.genuine_human_reference.eq('').all()

def test_historical_baseline_consistency():
    d=read(ROOT/'outputs/HISTORICAL_BASELINE_CONSISTENCY.csv');assert len(d)==36 and d.pass_check.map(truth).all()

def test_no_event_id_blacklist_in_executable_rule_logic():
    for n in ['e4_registry.py','e4_measure.py']:
        s=(ROOT/'scripts'/n).read_text(encoding='utf-8');assert not re.search(r'(V9EVT-|P2A32VN-)[a-f0-9]{10}',s)
        assert 'mrl_full' not in s if n=='e4_registry.py' else True

def test_preservation_receipt():
    receipt=json.loads((ROOT/'evidence/FINAL_PRESERVATION_VERIFICATION.json').read_text());assert receipt['files']>=2567 and receipt['changed']==[] and receipt['missing']==[]

def test_report_regeneration_handles_existing_numeric_enrichment_columns():
    from report_e4 import main
    files=['BASELINE_VS_E4_RESULTS.csv','RECOVERED_DOCUMENT_REVIEW.csv','E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv','outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv','E4_FINAL_SCIENTIFIC_RESULTS.md','PAKDD_APPLIED_FINAL_EMPIRICAL_READINESS.md']
    main();first={p:sha(ROOT/p) for p in files}
    main();assert first=={p:sha(ROOT/p) for p in files}
