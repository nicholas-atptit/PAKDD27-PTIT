from common import *
from final_analysis import FINAL,B0,MAIN,path_equal,mrl
from e4_registry import metadata_role_decision,select_members
from e4_measure import original_timeline_boundary
from vdq import estimands as es
from pypdf import PdfReader
from PIL import Image
import xml.etree.ElementTree as ET

def test_explicit_rights_deadline_role_is_separate_from_unknown_offering_validity():
    r=metadata_role_decision('Deadline of Trading of Rights Issue of Synthetic Issuer (TEST-R)')
    assert r['underlying_event_validity']=='UNRESOLVED' and r['disclosure_role']=='IMPLEMENTATION_NOTICE'
    assert not r['source_qualifying_record'] and r['event_instrument']=='LISTED_SUBSCRIPTION_RIGHTS_TRADING'
    assert metadata_role_decision('Initial issuer rights offering approved')=={}

def synthetic_registry():
    return pd.DataFrame([dict(event_id='OLD_INVALID',original_registry_member=True,underlying_event_validity='NOT_ELIGIBLE',source_qualifying_record=False,strict_source_confirmed=False,source_hash='DOC_A',group_has_baseline=True,realization_status='ROUTINE_NOTICE',underlying_event_id='UE_A',event_timestamp='2024-01-01',materiality_status='NO_NEW_CHANGE',canonical_event_id=''),dict(event_id='NEW_VALID',original_registry_member=False,underlying_event_validity='VALID',source_qualifying_record=True,strict_source_confirmed=True,source_hash='DOC_B',group_has_baseline=False,realization_status='REALIZED_ISSUER_CREDIT_RATING_UPGRADE',underlying_event_id='UE_B',event_timestamp='2024-01-02',materiality_status='EXPLICIT_FINANCING_RISK_CHANGE',canonical_event_id='NEW_VALID')])

def test_semantic_ablation_holds_new_source_intake_universe_fixed():
    d=synthetic_registry();assert select_members(d,semantic=False).tolist()==[True,True]
    assert select_members(d).tolist()==[False,True]

def test_new_root_boundary_counterfactual_uses_original_timeline():
    d=pd.DataFrame([dict(event_id='EARLY',original_registry_member=True,security_id='SEC',effective_session=pd.Timestamp('2024-01-01')),dict(event_id='NEXT',original_registry_member=True,security_id='SEC',effective_session=pd.Timestamp('2024-01-10'))])
    r=dict(original_registry_member=False,security_id='SEC',effective_session=pd.Timestamp('2024-01-05'),frozen_next_session='')
    b,eid=original_timeline_boundary(d,r);assert b==pd.Timestamp('2024-01-10') and eid=='NEXT'
    r['original_registry_member']=True;assert pd.isna(original_timeline_boundary(d,r)[0])

def test_later_context_does_not_masquerade_as_exact_initial_source():
    e=read(ROOT/'FINAL_EVENT_REGISTRY.csv');d=e[e.source_event_key=='MAPI_PUI_CONTROL_ACQUISITION_20260508']
    assert len(d)==3 and d.underlying_event_id.nunique()==1 and not d.source_original_document_available.map(truth).any()
    first=d[d.disclosure_role=='INITIAL_DISCLOSURE'];assert len(first)==1 and first.event_date.iloc[0]=='2026-05-08'
    assert not d.strict_source_confirmed.map(truth).any()
    line=read(ROOT/'SOURCE_TO_EVENT_LINEAGE.csv');x=line[line.document_sha256.str.startswith('9f6aca52')]
    assert len(x)==3 and x.source_publication_date.eq('2026-06-17').all()
    assert '17June2026' in (ROOT/'PAKDD_AUTHOR_RESULTS_HANDOFF.md').read_text(encoding='utf-8')

def test_ylt_source_supports_commitment_not_unapproved_proposal_or_exact_bytes():
    e=read(ROOT/'FINAL_EVENT_REGISTRY.csv');d=e[e.source_event_key=='YTLPI_SIPP_RANHILL_CONTROL_ACQUISITION_20240528']
    assert len(d)==1 and d.underlying_event_validity.eq('VALID').all()
    assert d.realization_status.eq('SIGNED_MAJORITY_CONTROL_ACQUISITION').all() and not d.strict_source_confirmed.map(truth).any()

def test_all_b0_paths_are_reconstructed_without_editing_saved_outcomes():
    c=read(ROOT/'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv');assert c.event_id.nunique()==57 and c.pass_check.map(truth).all()
    p=pd.read_parquet(ROOT/'outputs/B0_RECONSTRUCTED_PATHS.parquet');old=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv');old=old[old.condition==B0].set_index('event_id')
    for eid,g in p.groupby('event_id'):
        r=old.loc[eid];assert len(g)==int(r.c_full)
        x=g.analysis_close.to_numpy(float)/float(r.reference_price)-1
        assert np.isclose(x.min(),float(r.mrl_full),atol=1e-12,rtol=0)
        assert np.argmin(x)+1==int(r.t_bottom)

def test_primary_pairs_have_source_links_and_unmatched_rows_are_not_pairs():
    m=read(ROOT/'MATCHED_EVENT_COMPARISON.csv');p=m[m.match_scope=='SOURCE_LINKED_UNDERLYING_EVENT']
    assert len(p)>0 and p.membership.eq('MATCHED').all() and p.source_hashes.ne('').all() and p.source_event_key.ne('').all()
    assert m[m.membership!='MATCHED'].paired_mrl_delta.eq('').all()
    diagnostic=m[m.match_scope=='SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK'];assert diagnostic.source_event_key.eq('').all()

def test_boolean_path_counts_partition_pairs_without_bitwise_object_error():
    s=read(ROOT/'outputs/MATCHED_COMPARISON_SUMMARY.csv')
    for r in s.itertuples():assert int(r.unchanged_paths)>=0 and int(r.changed_paths)>=0 and int(r.unchanged_paths)+int(r.changed_paths)==int(r.n)

def test_censored_duration_is_not_reported_as_observed_recovery_time():
    m=read(ROOT/'MATCHED_EVENT_COMPARISON.csv');m=m[m.membership=='MATCHED'];both=m.historical_recovered.map(truth)&m.final_recovered.map(truth)
    assert m[~both].paired_observed_recovery_time_delta.eq('').all()
    assert np.allclose(m[both].paired_observed_recovery_time_delta.astype(float),m[both].final_duration.astype(float)-m[both].historical_duration.astype(float),atol=1e-12,rtol=0)

def test_pair_specific_boundary_decomposition_has_actual_support():
    m=read(ROOT/'MATCHED_EVENT_COMPARISON.csv');m=m[m.membership=='MATCHED'];counts=pd.to_numeric(m.boundary_counterfactual_n)
    assert np.isfinite(counts).all() and counts.ge(0).all() and np.equal(counts,np.floor(counts)).all()
    ok=counts>0
    assert np.allclose(m.loc[ok,'boundary_induced_mrl_delta'].astype(float)+m.loc[ok,'other_measurement_mrl_delta'].astype(float),m.loc[ok,'paired_mrl_delta'].astype(float),atol=1e-12,rtol=0)
    assert m[~ok].boundary_induced_mrl_delta.eq('').all()

def test_common_window_values_recomputed_from_observed_prices():
    c=read(ROOT/'COMMON_SUPPORT_ANALYSIS.csv');old=pd.read_parquet(ROOT/'outputs/B0_RECONSTRUCTED_PATHS.parquet');new=pd.read_parquet(ROOT/'outputs/E4_PRICE_PATH_OBSERVATIONS.parquet');new=new[new.condition==MAIN]
    for r in c[c.design=='IDENTICAL_CALENDAR_INTERSECTION'].itertuples():
        a=old[old.event_id==r.historical_event_id];b=new[new.event_id==r.final_event_id];dates=set(a.date)&set(b.date)
        assert len(dates)==int(r.common_n)
        if dates:
            aa=a[a.date.isin(dates)].sort_values('date');bb=b[b.date.isin(dates)].sort_values('date')
            assert np.array_equal(aa.date.to_numpy(),bb.date.to_numpy())
            value=mrl(bb,bb.reference_price.iloc[0])-mrl(aa,aa.reference_price.iloc[0]);assert np.isclose(value,float(r.paired_common_mrl_delta),atol=1e-12,rtol=0)
        else:assert not truth(r.supported) and r.paired_common_mrl_delta==''

def test_complete_horizon_support_never_uses_available_prefix_as_full_horizon():
    c=read(ROOT/'COMMON_SUPPORT_ANALYSIS.csv')
    for h in es.H:
        g=c[c.design==f'COMPLETE_COMMON_HORIZON_{h}'];ok=g.historical_available_n.astype(int).ge(h)&g.final_available_n.astype(int).ge(h)
        assert g.supported.map(truth).tolist()==ok.tolist()
        assert g[~ok].paired_common_mrl_delta.eq('').all() and g[ok].common_n.astype(int).eq(h).all()

def test_survival_risk_sets_and_censoring_partition_every_horizon():
    d=read(ROOT/'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv')
    for r in d.itertuples():assert int(r.recovered_before)+int(r.censored_before)+int(r.at_risk_start)==int(r.n)
    un=d[~d.identified.map(truth)];assert un.recovery.eq('').all() and un.rmst_h.eq('').all()

def test_presentation_rule_is_support_based_and_independent_of_recovery_values():
    d=read(ROOT/'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv');cfg=json.loads((ROOT/'config/final_analysis_v1.json').read_text());expected=[]
    for h in cfg['horizons']:
        g=d[d.horizon==str(h)];ok=all(truth(r.identified) and int(r.at_risk_start)>=max(cfg['support_floor_at_horizon'],int(np.ceil(cfg['support_fraction_at_horizon']*int(r.n)))) and int(r.at_risk_security_clusters)>=cfg['support_distinct_securities_at_horizon'] for r in g.itertuples())
        if ok:expected.append(h)
    decision=json.loads((ROOT/'outputs/HEADLINE_ESTIMAND_DECISION.json').read_text());assert decision['eligible_common_primary_horizons']==expected
    if not expected:assert decision['primary_downstream_demonstration']=='MATCHED_AND_COMMON_SUPPORT_MRL_AND_MEASUREMENT_PROPAGATION'

def test_ablation_universe_and_matched_denominators_are_explicit():
    co=pd.read_parquet(ROOT/'FINAL_ANALYTICAL_COHORT.parquet');a=co[(co.engine_condition==MAIN)&co.active];b=co[(co.engine_condition=='E4_WITHOUT_SEMANTIC')&co.active]
    assert set(a.underlying_event_id)<=set(b.underlying_event_id)
    ab=read(ROOT/'FINAL_QC_ABLATIONS.csv');detail=read(ROOT/'outputs/ABLATION_MATCHED_PATH_DETAILS.csv');assert len(ab)==6
    for r in ab.itertuples():
        g=detail[detail.condition==r.condition];assert len(g)==int(r.matched_records)
        assert int(g.path_changed.map(truth).sum())==int(r.changed_matched_paths)
        assert np.isclose(g.paired_mrl_delta.astype(float).mean(),float(r.mean_paired_mrl_delta),atol=1e-12,rtol=0)

def test_missing_id_count_units_do_not_confuse_invalid_pairs_with_false_economic_matches():
    q=read(ROOT/'QC_FAILURE_MODE_EVIDENCE.csv').set_index('failure_mode').loc['MISSING_ID'];p=read(ROOT/'outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv');blank=p[p.machine_canonical_a.eq('')&p.machine_canonical_b.eq('')]
    assert int(q.actual_affected_record_count)==len(blank)
    assert int(float(q.apparent_literal_Q5_FP_artifacts))==int((~blank.q5_linked_after_closure.map(truth)).sum())
    assert int(float(q.non_evaluable_pairs))==int(p.e4_safe_comparison.eq('NOT_APPLICABLE').sum())

def test_source_missing_exposure_is_finite_and_does_not_block_unaffected_work():
    x=read(ROOT/'SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv');assert len(x)==53 and x.packet_id.is_unique
    assert not x.blocks_failure_analysis.map(truth).any() and x.downstream_exposure.ne('').all()

def test_independent_human_reference_fields_stay_blank():
    fresh=read(ROOT/'outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv');assert len(fresh)==48 and fresh.genuine_human_reference.eq('').all()
    assert read(ROOT/'FINAL_EVENT_REGISTRY.csv').human_adjudicator_final_label.eq('').all()
    assert sha(ROOT/'inputs/label.xlsx')=='21793f45f759f70064f06eb7b32ad6ed22add8bd6d6c6e52a35d24bc91ff43eb'

def test_six_scientific_figures_have_valid_standalone_exports_and_data():
    d=read(ROOT/'figures/FIGURE_MANIFEST.csv');assert d.figure.nunique()==6 and len(d)==18
    for r in d.itertuples():
        p=ROOT/r.path;assert sha(p)==r.sha256 and sha(ROOT/r.data_path)==r.data_sha256
        if p.suffix=='.pdf':assert len(PdfReader(p).pages)==1
        elif p.suffix=='.svg':assert ET.parse(p).getroot().tag.endswith('svg')
        else:
            with Image.open(p) as im:assert im.width>1000 and im.height>700

def test_claim_categories_and_all_referenced_artifacts_exist():
    d=read(ROOT/'outputs/CLAIM_EVIDENCE_MATRIX.csv');assert d.claim_id.is_unique and len(d)>=15
    assert set(d.evidence_category)=={'A_DIRECTLY_ESTABLISHED','B_ASSUMPTION_QUALIFIED','C_NOT_ESTABLISHED'}
    for r in d.itertuples():
        for path in r.supporting_artifact.split('; '):assert (ROOT/path).exists(),path
        assert r.data_denominator and r.appropriate_reporting_language and r.prohibited_overinterpretations

def test_harmonized_family_display_preserves_counts_and_does_not_change_registry():
    d=read(ROOT/'figures/figure3_cohort_composition_data.csv');d['n']=d.n.astype(int)
    for condition,g in d.groupby('condition'):
        raw=g[g.dimension=='family'].n.sum();harm=g[g.dimension=='harmonized_family'].n.sum();assert raw==harm
