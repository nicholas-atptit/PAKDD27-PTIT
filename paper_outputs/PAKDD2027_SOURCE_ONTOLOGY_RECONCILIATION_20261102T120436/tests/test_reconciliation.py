"""New source/ontology/graph/intake checks. No historical experiment is run."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from common import *
from h4_contract import *
from plan_independent_sample import zero_hit_sample_size
from openpyxl import load_workbook
from scipy.stats import hypergeom
import pytest
import subprocess
import itertools


@pytest.mark.parametrize('a,b,expected',[('','','NOT_APPLICABLE_CANONICAL_ID_MISSING'),('','x','NOT_APPLICABLE_CANONICAL_ID_MISSING'),('x','','NOT_APPLICABLE_CANONICAL_ID_MISSING'),('x','x','SAME'),('x','y','DIFFERENT')])
def test_missing_canonical_is_never_shared(a,b,expected):assert actual_canonical_relation(a,b)==expected


def test_transitive_graph_and_unknown_node():
    d=graph(['a','b','c','d'],[('b','a'),('b','c')])
    assert d['a']==d['b']==d['c'] and d['d']!=d['a']
    with pytest.raises(ValueError):graph(['a'],[('a','b')])


def test_graph_reconstructs_actual_human_q5():
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv').set_index('packet_id')
    edges={(pid,t) for pid,r in z.iterrows() for t in links(r[q(5)])}
    assert len(edges)==226 and all((b,a) in edges for a,b in edges)
    assert all(a!=b and z.loc[a,'security_id']==z.loc[b,'security_id'] for a,b in edges)
    d=graph(list(z.index),edges)
    assert len(set(d.values()))==230
    assert all(d[pid]==r.human_group for pid,r in z.iterrows())


def test_pair_counts_from_rows_not_report():
    d=read(ROOT/'outputs/QC4_ALL_SAME_SECURITY_PAIRS.csv')
    assert len(d)==363 and not d[['event_id_a','event_id_b']].duplicated().any()
    proper=[actual_canonical_relation(a,b) for a,b in zip(d.machine_canonical_a,d.machine_canonical_b)]
    assert proper==d.proper_machine_relation.tolist()
    def count(x,pred):
        ref=x.q5_linked_after_closure.eq('True')
        return [int((pred&ref).sum()),int((pred&~ref).sum()),int((~pred&ref).sum()),int((~pred&~ref).sum())]
    assert count(d,d.machine_canonical_a.eq(d.machine_canonical_b))==[76,232,2,53]
    t=d[d.proper_machine_relation.ne('NOT_APPLICABLE_CANONICAL_ID_MISSING')]
    assert len(t)==53 and count(t,t.proper_machine_relation.eq('SAME'))==[16,1,2,34]
    assert len(d)-len(t)==310
    both=d.machine_canonical_a.eq('')&d.machine_canonical_b.eq('')
    assert both.sum()==291 and (both&d.q5_linked_after_closure.eq('False')).sum()==231


def test_workbook_originals_and_blank_final_fields():
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv').set_index('packet_id')
    pending=set(read(ROOT/'inputs/HUMAN_ADJUDICATION_REQUIRED.csv').packet_id)
    wb=load_workbook(ROOT/'PRIORITIZED_FINAL_ADJUDICATION.xlsx',read_only=True,data_only=False)
    rows=list(wb['adjudication'].values);d=pd.DataFrame(rows[1:],columns=rows[0]).fillna('')
    assert len(d)==147 and set(d.packet_id)==pending|{'HA-0047','HA-0133'}
    assert d[FINAL_FIELDS].eq('').all().all()
    for r in d.to_dict('records'):
        for c in ['event_id','market','ticker','date','official_title_verbatim',*[q(n,rv) for rv in [1,2] for n in range(1,7)]]:assert str(r[c])==z.loc[r['packet_id'],c]
    assert set(d.loc[d.packet_id.isin(['HA-0047','HA-0133']),q(1)])=={'NO'}
    assert set(d.loc[d.packet_id.isin(pending),q(1)])=={'YES','NO','UNSURE'}
    for s,cols in [('event_decisions',[c for c in wb['event_decisions'].values.__iter__().__next__() if c.startswith(('final_','source_evidence','human_approval'))]),('author_interpretations',['decision_type','decision_text','author_name','approved_at_utc','approval_evidence_locator']),('pair_review',['final_pair_relation','adjudicator_name','adjudicator_rationale'])]:
        rr=list(wb[s].values);x=pd.DataFrame(rr[1:],columns=rr[0]).fillna('');assert x[cols].eq('').all().all()


def test_priorities_follow_saved_dependencies():
    d=read(ROOT/'contracts/FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv')
    reg=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv')
    for r in d.itertuples():
        deps=set(reg.loc[reg.boundary_event_id.eq(r.event_id)&reg.outcome_eligible.eq('True'),'event_id'])
        assert int(r.dependent_path_count)==len(deps)
        assert links(r.dependent_event_ids)==deps
    assert not set(d)&{'MRL','duration','reference_price','drawdown','recovered'}
    expected=d.sort_values(['priority_band','affected_path_count','packet_id'],key=lambda x:pd.to_numeric(x) if x.name!='packet_id' else x,ascending=[True,False,True],kind='stable')
    assert d.packet_id.tolist()==expected.packet_id.tolist()


def test_document_inventory_and_claims_are_grounded():
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    assert set(inv.packet_id)<=set(z.packet_id)
    for r in inv[inv.exists.eq('True')].itertuples():assert Path(r.path).is_file() and sha(Path(r.path))==r.sha256
    pdf=inv[inv.artifact_kind.eq('OFFICIAL_ORIGINAL_PDF')]
    assert pdf.sha256.nunique()==78
    for r in pdf.drop_duplicates('path').itertuples():assert Path(r.path).read_bytes().startswith(b'%PDF-')
    pending=set(read(ROOT/'inputs/HUMAN_ADJUDICATION_REQUIRED.csv').packet_id)
    doc=set(inv.loc[inv.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT']),'packet_id'])
    assert len(pending&doc)==79
    manual=read(ROOT/'MANUAL_SOURCE_ACQUISITION_QUEUE.csv')
    assert set(manual.packet_id)==pending-doc and len(manual)==66
    assert manual[['manual_operator','acquired_at_utc','document_path','sha256','content_match_verified_by']].eq('').all().all()
    claims=read(ROOT/'evidence/REVIEWER_DOCUMENT_CLAIM_CORROBORATION.csv')
    assert len(claims)==19 and claims.original_document_bytes_now_available.eq('True').all()
    assert claims.process_attestation_status.eq('DOCUMENT_EXISTENCE_CORROBORATED_NOT_PROOF_REVIEWER_OPENED_IT').all()


def test_api_identity_and_source_observation_bindings():
    api=read(ROOT/'evidence/OFFICIAL_API_IDENTITY_CHECKS.csv')
    assert len(api)>0 and api[['record_id_matches','title_matches','ticker_matches','api_success']].eq('True').all().all()
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    obs=json.loads((ROOT/'config/source_observations_v1.json').read_text(encoding='utf-8'))
    assert obs['status']=='DIRECT_DOCUMENT_FACT_OBSERVATIONS_ONLY_NOT_AI_ADJUDICATION_LABELS'
    for o in obs['observations']:
        for pid in o['packet_ids']:assert ((inv.packet_id==pid)&(inv.sha256==o['source_sha256'])&(inv.artifact_kind=='OFFICIAL_ORIGINAL_PDF')).any()
    assert all('final_decision' not in o for o in obs['observations'])


def test_acquisition_stopped_at_actual_access_block():
    acq=read(ROOT/'evidence/ACQUISITION_RESULTS.csv')
    idx=acq[acq.host.eq('www.idx.co.id')]
    assert idx.status.eq('ACCESS_CONTROL_BLOCKED').sum()==1
    assert idx.status.eq('NOT_ATTEMPTED_HOST_ACCESS_BLOCK').sum()==71
    assert (idx.loc[idx.status.eq('NOT_ATTEMPTED_HOST_ACCESS_BLOCK'),'http_status']=='').all()
    assert not acq.requested_url.duplicated().any()


def fixture_packet():
    original=read(ROOT/'outputs/FINAL_ADJUDICATION_SCOPE.csv').head(1)
    d=original.copy()
    values=dict(adjudication_status='FINAL',underlying_event_qualifies='YES',disclosure_role='INITIAL',issuer_focal='YES',mentioned_instruments='SHARE',equity_path_eligible='YES',final_ontology_family='PAYMENT_DEFAULT',canonical_event_id=d.iloc[0].event_id,evidence_sha256='synthetic_hash',ontology_clause_ids='MD_MATERIAL_CHANGE;YAML_EXPLICIT_CONCEPT',policy_decision_ids='MATERIAL_CHANGE',adjudicator_name='SYNTHETIC_TEST_ONLY',adjudicated_at_utc='2026-11-02T00:00:00Z',adjudicator_rationale='Synthetic schema test; never an empirical human decision')
    for c,v in values.items():d[c]=v
    return original,d


def test_packet_schema_fixture_passes_only_as_schema():
    original,d=fixture_packet();assert validate_packets(d,original,{'synthetic_hash'},{'MATERIAL_CHANGE'})==[]


@pytest.mark.parametrize('field,value,fragment',[(q(1),'NO','original human'),('adjudication_status','UNRESOLVED','no FINAL'),('underlying_event_qualifies','UNSURE','unresolved'),('disclosure_role','PLAN','unresolved disclosure role'),('final_ontology_family','UNAPPROVED_CONCEPT','outside frozen'),('evidence_sha256','other','source hash'),('policy_decision_ids','UNKNOWN','unapproved'),('ontology_clause_ids','NEW_POLICY','unknown ontology'),('adjudicated_at_utc','2026-11-02','non-UTC')])
def test_packet_rejects_bad_contract_values(field,value,fragment):
    original,d=fixture_packet();d[field]=value
    assert any(fragment in e for e in validate_packets(d,original,{'synthetic_hash'},{'MATERIAL_CHANGE'}))


def test_evidence_must_belong_to_this_event():
    _,d=fixture_packet()
    registry=pd.DataFrame([{'event_id':'E2','source_evidence_sha256':'synthetic_hash'}])
    evidence=pd.DataFrame([{'event_id':d.iloc[0].event_id,'sha256':'synthetic_hash'}])
    assert validate_evidence_binding(d,registry,evidence)==['E2: evidence hash not bound to this event']


def fixture_registry():
    meta=pd.DataFrame([{'event_id':'A','security_id':'S','event_timestamp':'2024-01-01T00:00:00Z'},{'event_id':'B','security_id':'S','event_timestamp':'2024-02-01T00:00:00Z'}])
    d=meta.copy()
    for c,v in {'final_registry_action':'KEEP_CANONICAL','final_family':'PAYMENT_DEFAULT','final_equity_path_eligible':'YES','source_evidence_sha256':'synthetic_hash','human_approval_name':'SYNTHETIC_TEST_ONLY','human_approval_timestamp':'2026-11-02T00:00:00Z','human_approval_rationale':'Synthetic test; no empirical decision'}.items():d[c]=v
    d['final_canonical_event_id']=d.event_id
    return meta,d


def test_registry_structure_and_illegal_links():
    meta,d=fixture_registry();pop=meta.rename(columns={'event_id':'event_id_v9'})
    assert validate_registry(d,meta,pop,{'synthetic_hash'})==[]
    d.loc[0,['final_registry_action','final_canonical_event_id']]=['LINK_UPDATE','B']
    assert any('later than disclosure' in e for e in validate_registry(d,meta,pop,{'synthetic_hash'}))
    d.loc[0,'final_canonical_event_id']=''
    assert any('identity missing' in e for e in validate_registry(d,meta,pop,{'synthetic_hash'}))
    meta.loc[1,'security_id']='OTHER';d.loc[0,'final_canonical_event_id']='B'
    assert any('crosses security' in e for e in validate_registry(d,meta,pop,{'synthetic_hash'}))


def test_alias_and_registry_contradiction_rejected():
    _,d=fixture_packet();d=pd.concat([d,d],ignore_index=True);d.loc[1,'equity_path_eligible']='NO'
    reg=pd.DataFrame([{'event_id':d.iloc[0].event_id,'final_registry_action':'EXCLUDE'}])
    assert any('aliases' in e for e in validate_cross_contracts(d,reg))


def test_policy_amendment_never_enters_frozen_h4():
    policy=pd.DataFrame([{'topic':t,'decision_type':'EXISTING_RULE_INTERPRETATION','author_name':'SYNTHETIC_TEST_ONLY','approved_at_utc':'2026-11-02T00:00:00Z','decision_text':'Synthetic schema test, not authorization','approval_evidence_locator':'SYNTHETIC'} for t in POLICY_TOPICS])
    att={k:'SYNTHETIC_TEST_ONLY' for k in ['adjudicator_name','supplied_by','attestation_evidence_locator']};att['attested_at_utc']='2026-11-02T00:00:00Z';att['independent_third_party_attestation']='YES'
    assert not validate_policy(policy,att)[0]
    policy.loc[0,'decision_type']='POLICY_AMENDMENT'
    assert any('separately versioned' in e for e in validate_policy(policy,att)[0])
    assert validate_policy(policy,{})[0]


def test_zero_hit_plan_minimality_and_original_weights():
    d=read(ROOT/'outputs/INDEPENDENT_REJECTED_SAMPLE_PLAN.csv')
    assert len(d)==12 and d.original_n_h.astype(int).sum()==176
    assert d.planned_new_document_n_h.astype(int).sum()==3488
    for r in d.itertuples():
        N,n=int(r.remaining_N_h),int(r.planned_new_document_n_h);K=int(r.K_at_threshold)
        assert (n,K)==zero_hit_sample_size(N)[:2]
        assert hypergeom.pmf(0,N,K,n)<=.05/12 and hypergeom.pmf(0,N,K,n-1)>.05/12
        assert float(r.original_inclusion_probability)==pytest.approx(int(r.original_n_h)/int(r.original_N_h))
        assert float(r.original_weight)==pytest.approx(int(r.original_N_h)/int(r.original_n_h))
    assert zero_hit_sample_size(0)==(0,0,1.)


@pytest.mark.parametrize('execute',[False,True])
def test_actual_blank_h4_intake_fails_before_estimation(execute):
    assert not (ROOT/'future_runs').exists()
    result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/rebuild_h4_when_ready.py')]+(['--execute'] if execute else []),capture_output=True,text=True)
    assert result.returncode==2
    receipt=json.loads((ROOT/'outputs/H4_CONTRACT_VALIDATION.json').read_text(encoding='utf-8'))
    assert receipt['status']=='NOT_AVAILABLE' and receipt['dependency_count']>0 and not receipt['experiments_executed']
    assert not (ROOT/'future_runs').exists()


def test_malformed_input_also_fails_closed_with_receipt(tmp_path):
    p=tmp_path/'SYNTHETIC_BAD_SCHEMA.csv';p.write_text('wrong_column\nsynthetic_not_a_human_decision\n',encoding='utf-8')
    command=[sys.executable,'-B',str(ROOT/'scripts/rebuild_h4_when_ready.py')]
    result=subprocess.run(command+['--registry',str(p),'--execute'],capture_output=True,text=True)
    assert result.returncode==2
    receipt=json.loads((ROOT/'outputs/H4_CONTRACT_VALIDATION.json').read_text(encoding='utf-8'))
    assert receipt['status']=='NOT_AVAILABLE' and not receipt['experiments_executed']
    assert not (ROOT/'future_runs').exists()
    # Restore the real blank-template receipt; synthetic input is never evidence.
    assert subprocess.run(command,capture_output=True).returncode==2


def test_frozen_policy_original_inputs_and_historical_comparisons():
    r=json.loads((ROOT/'outputs/PROTECTED_INPUT_INTEGRITY.json').read_text(encoding='utf-8'))
    assert r['status']=='PASS' and r['prior_release']['checked']==1853
    for ext in ['yaml','md']:assert sha(ROOT/'inputs'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext))==sha(REPO/'paper_outputs/asean_event_recovery_v7_census_closure'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext))
    old=read(OLD/'FINAL_HUMAN_REFERENCED_RESULTS.csv');old=old[old.condition.isin(['B0_ORIGINAL_FROZEN','B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY'])].reset_index(drop=True)
    pd.testing.assert_frame_equal(read(ROOT/'outputs/HISTORICAL_B0_B5C_RETAINED.csv'),old)


def test_local_content_hash_census_and_distinct_date_axis():
    d=read(ROOT/'evidence/LOCAL_DOCUMENT_HASH_CENSUS.csv')
    assert len(d)==2458 and d.status.eq('HASHED_READ_ONLY').all()
    assert len(read(ROOT/'evidence/LOCAL_HASH_MATCHES_TO_RELEVANT_DOCUMENTS.csv'))==0
    t=read(ROOT/'evidence/SOURCE_TIMESTAMP_AXIS_AUDIT.csv')
    assert len(t)==39 and t.same_publication_instant.eq('True').all()
    assert t.local_calendar_date_equals_packet_date.eq('False').sum()==13
    assert all(pd.Timestamp(a)==pd.Timestamp(b) for a,b in zip(t.epoch_decoded_utc,t.preserved_population_event_timestamp))
