"""Source-feature ontology and event identity. No event-ID inclusion/exclusion rules.

Document hashes join factual source annotations; they are not outcome-dependent rules.
Human Q1 is copied, never replaced with an inferred human decision.
"""
from common import *
from vdq import io, pipeline, registry_qc as rq
import unicodedata

STRICT_STAGES={'REALIZED_REHABILITATION_TERMINATION_ORDER','REALIZED_ISSUER_CREDIT_RATING_UPGRADE',
               'COMPLETED_MAJOR_SUBSIDIARY_ASSET_ACQUISITION'}
COMMITMENT_STAGES={'FORMAL_TENDER_OFFER','FORMAL_TENDER_COMMENCEMENT','FORMAL_TENDER_COMMITMENT',
                   'DEFINITIVE_CONDITIONAL_MERGER_AGREEMENT','SIGNED_MAJORITY_CONTROL_ACQUISITION',
                   'MAJORITY_CONTROL_ACQUISITION_ANNOUNCEMENT','FORMAL_CAPITAL_REDUCTION_DECISION',
                   'SIGNED_MAJOR_ASSET_DIVESTMENT_AGREEMENT','SIGNED_MAJOR_ASSET_ACQUISITION_PENDING_COMPLETION'}
RESOLUTION_STAGES={'FINAL_BINDING_LITIGATION_RESOLUTION','FINAL_AWARD_AND_ENFORCEMENT_NOTICE','APPELLATE_MATERIAL_JUDGMENT_PENDING_REMEDIES'}
FOLLOWUP_STAGES={'OUTCOME_NOTICE','OUTCOME_NOTICE_COMPLETED_ACQUISITION','COMPLETED_MERGER_RESULT',
                 'FOLLOW_UP_CONTROL_ACQUISITION_DISCLOSURE',
                 'COMPLETED_MERGER_CONTROL_RESULT','CAPITAL_REDUCTION_RESULT','CAPITAL_REDUCTION_BUYBACK_RESULT',
                 'IMPLEMENTATION_RECORD_DATE','RIGHTS_IMPLEMENTATION_RECORD_DATE_CONDITIONAL','ISSUER_CASH_RIGHTS_IMPLEMENTATION',
                 'CONDITIONAL_RIGHTS_IMPLEMENTATION_NOTICE','TENDER_DOSSIER_AMENDMENT','TENDER_OFFER_AMENDMENT',
                 'ARBITRATION_AWARD_ENFORCEMENT_FOLLOW_UP','SUBSIDIARY_CAPITAL_REDUCTION_IMPLEMENTATION',
                 'CONDITION_SATISFIED_UPDATE','CONDITIONAL_PERIOD_EXTENSION','CONDITIONAL_PERIOD_AND_WORKS_AMENDMENT',
                 'VOLUNTARY_SUBSIDIARY_WINDING_UP_FOLLOW_UP','PROPOSED_MERGER_IFA_FOLLOW_UP',
                 'SIGNED_ADDITIONAL_SHIPBUILDING_UPDATE','MANDATORY_TENDER_AFTER_PRIOR_CONTROL_ACQUISITION'}
KNOWN_MATERIAL={'DOCUMENTED_CONTROL_ACQUISITION','EXPLICIT_CAPITAL_REDUCTION','EXPLICIT_CAPITAL_REDUCTION_PURPOSE',
                'EXPLICIT_LEGAL_CONTROL_CHANGE','EXPLICIT_FINANCING_RISK_CHANGE','EXPLICIT_MAJOR_CORPORATE_CONTROL_CHANGE',
                'EXPLICIT_LEGAL_EXPOSURE_RESOLUTION','EXPLICIT_MATERIAL_LITIGATION_DISCLOSURE','DOCUMENTED_LEGAL_CASH_FLOW_RESOLUTION',
                'DOCUMENTED_OPERATING_ASSET_CHANGE','FORMAL_SHARE_TRADING_SUSPENSION_AND_CONTROL_RESTRUCTURING',
                'ISSUER_RIGHTS_OFFERING','FORMAL_TAKEOVER_PROCESS','DOCUMENTED_FORMAL_TENDER_PROCESS',
                'DOCUMENTED_MATERIAL_CYBER_SERVICE_FAILURE','DOCUMENTED_MAJOR_OPERATING_ASSET_INTEREST','SOURCE_DOCUMENTED_FINANCING_RISK_ACTION'}

def nonblank(v):return pd.notna(v) and str(v).strip().lower() not in {'','nan','none','nat'}

def pair_match(a,b):
    return 'NOT_APPLICABLE' if not nonblank(a) or not nonblank(b) else ('SAME_EVENT' if a==b else 'DISTINCT_EVENTS')

class UnionFind:
    def __init__(self,values):self.parent={v:v for v in values}
    def find(self,x):
        if self.parent[x]!=x:self.parent[x]=self.find(self.parent[x])
        return self.parent[x]
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.parent[max(a,b)]=min(a,b)

def q5_graph(labels):
    keys=set(labels.packet_id);uf=UnionFind(keys);edges=[]
    refs={r.packet_id:{v.strip() for v in re.split('[;, ]+',r[q(5)]) if v.strip().upper() not in {'','NONE','N/A','NA'}} for _,r in labels.iterrows()}
    for a,rr in refs.items():
        for b in rr:
            valid=b in keys and a!=b;reciprocal=valid and a in refs[b]
            edges.append(dict(packet_id=a,reference_packet_id=b,target_exists=b in keys,self_link=a==b,reciprocal=reciprocal))
            if valid:uf.union(a,b)
    groups={a:uf.find(a) for a in keys}
    return pd.DataFrame(edges),groups

def family_for(f,default):
    s=f.get('record_stage') or f['stage'];i=f['instrument']
    if 'BOND_CASH_TENDER' in s:return 'DEBT_FINANCING'
    if s in {'OTHER_ISSUER_RIGHTS_SUBSCRIPTION_DECISION','BOND_INVESTMENT_APPROVAL'}:return 'INVESTMENT_OTHER_ISSUER'
    if s in {'SUBSIDIARY_CAPITAL_APPROVAL','SUBSIDIARY_CAPITAL_REDUCTION_IMPLEMENTATION','SUBSIDIARY_RIGHTS_LEFTOVER_PURCHASE_PLAN'}:return 'SUBSIDIARY_CAPITAL_TRANSACTION'
    if s in {'STOCK_DISTRIBUTION_ESOP_IMPLEMENTATION','STOCK_DISTRIBUTION_CAPITAL_APPROVAL','STOCK_DIVIDEND_IMPLEMENTATION'}:return 'STOCK_DISTRIBUTION'
    if 'SHAREHOLDER_TRANSACTION_NOTICE' in s or 'INSIDER_SHARE_TRANSACTION' in s:return 'HOLDER_TRANSACTION'
    if s in {'MEETING_NOTICE_AND_BOARD_NOMINATIONS','ROUTINE_DIRECTOR_NOMINATION_NOTICE','ANNUAL_MANDATE_RENEWAL_CIRCULAR','ANNUAL_BUSINESS_PLAN','ORDINARY_OFFICER_RETIREMENT'}:return 'ROUTINE_GOVERNANCE'
    if s=='TRADING_RESUMPTION_REQUEST':return 'TRADING_RESUMPTION'
    if s=='COURT_DENIAL_NO_NEW_PLAN_CHANGE':return 'REGULATORY_LEGAL'
    if s in {'INTERNAL_RESTRUCTURING_DECISION','INTERNAL_SUBSIDIARY_MERGER_AMENDMENT','COMMON_CONTROL_INTERNAL_TRANSFER'}:return 'INTERNAL_RESTRUCTURING'
    if s in {'VOLUNTARY_SUBSIDIARY_WINDING_UP_FOLLOW_UP','VOLUNTARY_SOLVENT_SUBSIDIARY_DISSOLUTION','INACTIVE_SUBSIDIARY_LIQUIDATION_AND_CAPEX_PLAN'}:return 'SUBSIDIARY_ADMINISTRATION'
    if 'RATING' in s:return 'CREDIT_RATING'
    if 'SANCTION' in s:return 'REGULATORY_LEGAL'
    if 'CYBER' in s:return 'CYBER_TECHNICAL'
    if 'CHARTER' in s or 'SHIPBUILDING' in s:return 'MAJOR_CONTRACT'
    if 'RIGHTS' in s and i.startswith('RIGHTS'):return 'RIGHTS_OFFERING'
    if 'CAPITAL_REDUCTION' in s:return 'CAPITAL_REDUCTION'
    if any(k in s for k in ['JUDGMENT','LITIGATION','AWARD','CLAIM_']):return 'REGULATORY_LEGAL'
    if 'REHABILITATION' in s or 'COURT_DENIAL' in s:return 'DEFAULT_DISTRESS'
    if 'SUSPENSION' in s:return 'SUSPENSION'
    if any(k in s for k in ['TENDER','MERGER','ACQUISITION']):return 'M&A_CONTROL'
    return default

def fact_decision(f,default=''):
    s,m=f.get('record_stage') or f['stage'],f['materiality'];role='INITIAL_DISCLOSURE';potential=True;valid='UNRESOLVED';tier='UNRESOLVED';strict=False
    reason='SOURCE_FACTS_ESTABLISHED_MATERIALITY_OR_REALIZATION_UNRESOLVED'
    if s in FOLLOWUP_STAGES:role='FOLLOW_UP'
    if 'AMENDMENT' in s and s not in COMMITMENT_STAGES:role='AMENDMENT'
    if 'RESULT' in s or s=='OUTCOME_NOTICE':role='OUTCOME_NOTICE'
    if 'IMPLEMENTATION' in s:role='IMPLEMENTATION_NOTICE'
    # Explicit no-change evidence and administrative categories implement frozen exclusions.
    negative=(m.startswith(('NO_IDENTIFIED','NO_FROZEN','NO_NEW_','EXPLICIT_NO_','ROUTINE_')) or
              s in {'DEBT_TERMS_AMENDMENT_NO_DEFAULT','COURT_DENIAL_NO_NEW_PLAN_CHANGE','VOLUNTARY_SUBSIDIARY_WINDING_UP_FOLLOW_UP'})
    if negative:
        valid='NOT_ELIGIBLE';tier='SOURCE_CONFIRMED';potential=False;reason='SOURCE_ESTABLISHES_NO_NEW_FROZEN_QUALIFYING_CHANGE'
    elif m in KNOWN_MATERIAL:
        valid='VALID';tier='SOURCE_SUPPORTED_INTERPRETATION';reason='SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE'
        if s in STRICT_STAGES:strict=True;tier='SOURCE_CONFIRMED'
    if any(v in s for v in ['PROPOSAL','PETITION_PENDING','BOARD_APPROVED_TRANSACTION_PLAN']):
        valid='UNRESOLVED';tier='UNRESOLVED';reason='PROPOSAL_OR_PETITION_IS_NOT_REALIZED_OUTCOME';strict=False
        role='PETITION' if 'PETITION' in s else 'PROPOSAL'
    if m=='UNDERLYING_TRANSACTION_PREDATES_ENTRY_WINDOW':
        valid='VALID';role='FOLLOW_UP';tier='SOURCE_SUPPORTED_INTERPRETATION';reason='PREWINDOW_UNDERLYING_TRANSACTION_NOT_NEW_EVENT';strict=False
    if s=='ISSUER_CASH_RIGHTS_IMPLEMENTATION' or s=='IMPLEMENTATION_RECORD_DATE':
        valid='VALID';tier='SOURCE_SUPPORTED_INTERPRETATION';reason='ISSUER_CASH_RIGHTS_VALID_BUT_INITIAL_PUBLIC_AUTHORIZATION_UNRECOVERED'
    qualifying=(valid!='NOT_ELIGIBLE' and role=='INITIAL_DISCLOSURE' and not any(v in s for v in ['PROPOSAL','PETITION_PENDING','BOARD_APPROVED_TRANSACTION_PLAN']))
    if s=='MERGER_IMPLEMENTATION_AND_FORMAL_FUTURE_SUSPENSION':
        # Keep the new formal suspension decision as a separate facet of a compound notice.
        qualifying=True;role='INITIAL_SUSPENSION_DECISION_AND_MERGER_IMPLEMENTATION';strict=False
    return dict(underlying_event_validity=valid,disclosure_role=role,focal_entity=f['focal'],event_instrument=f['instrument'],
                realization_status=s,materiality_status=m,evidence_tier=tier,strict_source_confirmed=strict,
                source_qualifying_record=qualifying,potentially_qualifying=potential,corrected_family=family_for(f,default),
                reason_code=reason,source_event_key=f['event_key'],unresolved_dependencies=f.get('unresolved',''),
                earliest_source_note=f.get('earlier_source',''))

def normalize_title(t):return re.sub(r'\W+',' ',unicodedata.normalize('NFC',str(t)).casefold()).strip()

def metadata_role_decision(title):
    # The official title establishes an administrative rights-instrument deadline,
    # while the initial offering's materiality and realization remain unverified.
    if re.search(r'\b(deadline|end)\b.*\btrading\b.*\brights?\s*issue\b',title,re.I):
        return dict(underlying_event_validity='UNRESOLVED',disclosure_role='IMPLEMENTATION_NOTICE',
            source_qualifying_record=False,potentially_qualifying=False,event_instrument='LISTED_SUBSCRIPTION_RIGHTS_TRADING',
            focal_entity='ISSUER_RIGHTS_INSTRUMENT_ADMINISTRATION',realization_status='RIGHTS_TRADING_DEADLINE',
            evidence_tier='PROVISIONAL',strict_source_confirmed=False,corrected_family='RIGHTS_OFFERING',
            reason_code='EXPLICIT_METADATA_RIGHTS_TRADING_DEADLINE_NOT_NEW_PRIMARY',
            unresolved_dependencies='Initial issuer offering source and materiality remain unverified; deadline role itself is explicit in official metadata')
    return {}

def build_registry(ctx):
    labels=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv');docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    extra=read(ROOT/'evidence/ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv');pop=pd.concat([io.population(),extra],ignore_index=True).fillna('').set_index('event_id_v9')
    base=ctx.events.set_index('event_id');docmap={}
    for d in docs.to_dict('records'):
        for eid in d['event_ids'].split(';'):docmap.setdefault(eid,[]).append(d)
    traced=read(CLOSE/'outputs/UNRESOLVED_ADJUDICATION_QUEUE.csv')
    traced=traced[traced['set']=='UNSAMPLED_CANDIDATE_DISCOVERED_DURING_FN_TRACING']
    save(traced,'inputs/NONPROBABILITY_TRACING_CANDIDATES.csv')
    ids=set(base.index)|set(labels.event_id)|set(docmap)|set(traced.record_id)
    edges,qgroups=q5_graph(labels);save(edges,'evidence/Q5_RECIPROCAL_LINK_CHECK.csv')
    rows=[];bodies=io.vn_bodies()
    for eid in sorted(ids):
        p=pop.loc[eid];ls=labels[labels.event_id==eid];ds=docmap.get(eid,[])
        if eid in base.index:r=base.loc[eid].to_dict()
        else:
            dec=rq.semantic_decision(p.headline_or_description,p.event_category,bodies.get(eid,''),issuer=p.issuer_name,ticker=p.ticker)
            r=dict(security_id=p.security_id,ticker=p.ticker,market=p.market,issuer_name=p.issuer_name,event_date=p.event_date,
                   event_timestamp=p.event_timestamp,timestamp_precision=p.timestamp_precision,headline=p.headline_or_description,
                   source=p.source,family=p.event_category,event_sign=p.event_sign,
                   effective_session=pipeline.effective_session(p.market,p.event_timestamp,p.timestamp_precision,ctx.calendars[p.market],ctx.params['timing_cutoffs_local']),
                   frozen_technical_main=False,frozen_rights_event=False,frozen_next_session='',frozen_strict_technical=False,frozen_strict_outcome=False,
                   semantic_status=dec.status,corrected_family=dec.corrected_family,semantic_reasons=';'.join(dec.reasons),
                   routine_type=dec.routine_type,instrument=dec.instrument,subject=dec.subject,rights_subtype=dec.rights_subtype,concepts=';'.join(dec.concepts),qc1_reasons='')
        r.update(event_id=eid,original_disclosure_id=eid,original_registry_member=eid in base.index,
                 packet_ids=';'.join(ls.packet_id),human_label=';'.join(sorted(set(ls.human_consensus))),
                 original_pipeline_label=r['semantic_status'],source_hash=';'.join(d['sha256'] for d in ds),
                 source_original_document_available=any('DISTRIBUTOR_COPY' not in d['origin'] and 'NOT_PACKET_ORIGINAL' not in d['origin'] for d in ds),
                 original_source_document=';'.join(d['path'] for d in ds),source_urls=';'.join(d['source_urls'] for d in ds),
                 q5_partial_component=';'.join(sorted({qgroups[v] for v in ls.packet_id})),human_adjudicator_final_label=';'.join(sorted(set(ls.adjudicator_final_label)-{''})))
        r['sampling_frame_membership']='ORIGINAL_EXCHANGE_DISCLOSURE_FRAME'
        if eid in set(extra.event_id_v9):
            r['original_disclosure_id']=p.original_disclosure_id;r['sampling_frame_membership']=p.sampling_frame_membership
            r['context_packet_ids']=p.context_packet_ids
            r['original_pipeline_label']='NEW_PUBLIC_SOURCE_NOT_IN_ORIGINAL_PIPELINE'
        if ds:
            keys={d['event_key'] for d in ds};assert len(keys)==1,(eid,keys)
            feature=ds[0].copy()
            for rule in json.loads(feature.get('record_stage_rules') or '[]'):
                if re.search(rule['pattern'],r['headline'],re.I):feature['record_stage']=rule['stage'];break
            r.update(fact_decision(feature,r['family']))
            if ds[0].get('issuer_legal_name'):r['issuer_name']=ds[0]['issuer_legal_name']
            if any('NOT_PACKET_ORIGINAL' in d['origin'] for d in ds):r['evidence_tier']='SOURCE_SUPPORTED_INTERPRETATION';r['strict_source_confirmed']=False
        else:
            invalid=r['semantic_status']=='CONFIRMED_INVALID'
            r.update(underlying_event_validity='NOT_ELIGIBLE' if invalid else 'UNRESOLVED',disclosure_role='UNRESOLVED',
                     focal_entity=r['subject'] or 'UNRESOLVED',event_instrument=r['instrument'] or 'UNRESOLVED',realization_status='SOURCE_DOCUMENT_UNAVAILABLE',
                     materiality_status='UNRESOLVED',evidence_tier='NOT_ELIGIBLE' if invalid else 'UNRESOLVED',strict_source_confirmed=False,
                     source_qualifying_record=not invalid,potentially_qualifying=not invalid,source_event_key='',
                     reason_code='FROZEN_RULE_CLEAR_METADATA_EXCLUSION' if invalid else 'SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY',
                     unresolved_dependencies='Original source and materiality/realization not authenticated in E4',earliest_source_note='')
        if not ds:r.update(metadata_role_decision(r['headline']))
        # Correct the demonstrated Vietnamese borrowing/fire lexical confusion generically.
        body=unicodedata.normalize('NFC',bodies.get(eid,''))
        loan_title=re.search(r'khoản\s*(đi\s*)?vay|khoan\s*(di\s*)?vay',unicodedata.normalize('NFC',r['headline']),re.I)
        if not ds and loan_title and re.search(r'khoản\s+(đi\s+)?vay|khoan\s+(di\s+)?vay',body,re.I) and not re.search(r'\b(cháy|hỏa hoạn)\b',body,re.I):
            r.update(corrected_family='DEBT_FINANCING',underlying_event_validity='NOT_ELIGIBLE',source_qualifying_record=False,potentially_qualifying=False,
                     reason_code='BORROWING_NOT_FIRE_NO_QUALIFYING_DEFAULT_ESTABLISHED',event_instrument='ISSUER_BORROWING',evidence_tier='SOURCE_SUPPORTED_INTERPRETATION')
        if not ds:
            case=re.search(r'Case\s+(?:Number\s*)?(\d+)',r['headline'],re.I) if re.search(r'PKPU|Postponement of Debt Payment Obligations',r['headline'],re.I) else None
            if case:
                r['candidate_process_key']='PKPU_CASE_'+case.group(1)+'_YEAR_UNVERIFIED'
                if re.search(r'trial|hearing|petition',r['headline'],re.I):
                    r.update(disclosure_role='PKPU_PROCEEDING_STAGE_UNRESOLVED',
                             realization_status='TRIAL_TITLE_DOES_NOT_IDENTIFY_ORDER_CONTENT',reason_code='PKPU_TITLE_NOT_PROOF_OF_GRANTED_INSOLVENCY_ORDER',
                             unresolved_dependencies='Original pleading/order and case year; filing/hearing is not proof of a granted PKPU order')
        r['nonprobability_tracing_candidate']=eid in set(traced.record_id)
        r['rights_event']=(r['corrected_family']=='RIGHTS_OFFERING' and r['event_instrument'].startswith('RIGHTS')) if ds else (bool(r['frozen_rights_event']) and r['underlying_event_validity']!='NOT_ELIGIBLE')
        r['equity_outcome_eligibility']='PENDING_MEASUREMENT_GATES'
        rows.append(r)
    ev=pd.DataFrame(rows)
    # Transaction/case keys are security scoped. Unlinked records remain independent and uncertain.
    ev['underlying_event_id']=[('UE-'+hashlib.sha256((r.security_id+'|'+r.source_event_key).encode()).hexdigest()[:20]) if r.source_event_key else 'UE-'+r.event_id for r in ev.itertuples()]
    ev['canonical_event_id']='';ev['group_role']='';ev['group_has_baseline']=False
    ev['underlying_first_public_entry_status']='UNRESOLVED_INITIAL_CHRONOLOGY'
    ev['earliest_supported_qualifying_public_id']=''
    ev['canonical_identity_status']='UNRESOLVED_NO_SOURCE_LINK'
    for _,g in ev.groupby('underlying_event_id'):
        candidates=g[g.source_qualifying_record]
        root=candidates.sort_values(['event_timestamp','event_id']).event_id.iloc[0] if len(candidates) else ''
        ev.loc[g.index,'canonical_event_id']=root
        ev.loc[g.index,'group_has_baseline']=bool(g.original_registry_member.any())
        ev.loc[g.index,'group_role']=['CANONICAL' if v==root else ('DUPLICATE_OR_UPDATE' if root else 'ROOT_UNRECOVERED_OR_NOT_QUALIFYING') for v in g.event_id]
        if len(g[g.underlying_event_validity=='VALID']):
            # A follow-up's role never invalidates its source-established underlying event.
            valid=g.index[g.underlying_event_validity!='NOT_ELIGIBLE'];ev.loc[valid,'underlying_event_validity']='VALID'
        if g.source_event_key.ne('').any():ev.loc[g.index,'canonical_identity_status']='SOURCE_TRANSACTION_OR_CASE_KEY'
        if g.materiality_status.eq('UNDERLYING_TRANSACTION_PREDATES_ENTRY_WINDOW').any():
            ev.loc[g.index,'underlying_first_public_entry_status']='OUTSIDE_ENTRY_WINDOW'
        elif root:
            rootrow=ev[ev.event_id==root].iloc[0]
            if rootrow.underlying_event_validity=='VALID' and rootrow.source_hash:
                ev.loc[g.index,'underlying_first_public_entry_status']='IN_ENTRY_WINDOW_UNDER_WORKING_EVENT_UNIT'
                ev.loc[g.index,'earliest_supported_qualifying_public_id']=root
    ev['analysis_episode_id']=ev.security_id+'|'+ev.effective_session.astype(str)
    ev['corrected_evidence_supported_classification']=np.where(ev.underlying_event_validity.eq('NOT_ELIGIBLE'),'NOT_ELIGIBLE',np.where(ev.underlying_event_validity.eq('UNRESOLVED'),'UNRESOLVED',ev.evidence_tier+'_VALID_UNDERLYING'))
    ev['underlying_source_hashes']=ev.groupby('underlying_event_id').source_hash.transform(lambda s:';'.join(sorted({v for value in s for v in value.split(';') if v})))
    ev['issuer_name_status']=np.where(ev.issuer_name.ne(''),'NAME_FROM_FROZEN_METADATA_OR_CAPTURED_SOURCE','LEGAL_NAME_UNAVAILABLE_IN_FROZEN_METADATA')
    ev['issuer']=np.where(ev.issuer_name.ne(''),ev.issuer_name,'ISSUER_CODE:'+ev.ticker+';LEGAL_NAME_UNVERIFIED')
    save(ev,'E4_CORRECTED_EVENT_REGISTRY.csv')
    save(ev[['event_id','packet_ids','underlying_event_id','canonical_event_id','group_role','source_event_key','q5_partial_component','source_hash','disclosure_role','effective_session','analysis_episode_id']],'E4_CORRECTED_CANONICAL_GROUPS.csv')
    return ev

def select_members(ev,scenario='MAIN',semantic=True,canonical=True):
    if not semantic:
        # Hold the admitted source-intake universe fixed when removing semantics.
        # Restoring only the old registry would also drop newly admitted E4 primaries.
        keep=ev.original_registry_member | select_members(ev,'MAIN',semantic=True,canonical=True)
    else:
        eligible=ev.underlying_event_validity.ne('NOT_ELIGIBLE') & ev.source_qualifying_record
        if scenario=='STRICT':keep=eligible & ev.strict_source_confirmed
        elif scenario=='EXCLUDE_UNRESOLVED':keep=eligible & ev.underlying_event_validity.eq('VALID')
        elif scenario=='INCLUDE_POSSIBLE':keep=eligible & (ev.source_hash.ne('') | ev.original_registry_member)
        else:keep=eligible & (ev.underlying_event_validity.eq('VALID') | ev.group_has_baseline)
        if scenario=='COMPLETION_ONLY':
            # Require captured completion for source-documented commitments, never silently
            # carry an uncompleted commitment into a condition named completion-only.
            for _,g in ev.groupby('underlying_event_id'):
                completed={'COMPLETED_MERGER_RESULT','COMPLETED_MERGER_CONTROL_RESULT','OUTCOME_NOTICE','OUTCOME_NOTICE_COMPLETED_ACQUISITION','CAPITAL_REDUCTION_RESULT','CAPITAL_REDUCTION_BUYBACK_RESULT','COMPLETED_MAJOR_SUBSIDIARY_ASSET_ACQUISITION'}
                done=g[g.realization_status.isin(completed) & g.underlying_event_validity.eq('VALID')]
                if g.realization_status.isin(COMMITMENT_STAGES).any():keep.loc[g.index]=False
                if len(done):
                    keep.loc[g.index]=False;keep.loc[done.sort_values(['event_timestamp','event_id']).index[0]]=True
        if scenario=='BROAD_LITIGATION_PROCESS':keep &= ~ev.realization_status.isin(RESOLUTION_STAGES)
    if not canonical and semantic:
        # Remove the event-unit gate: source-established follow-ups become separate document shocks.
        keep |= ev.underlying_event_validity.eq('VALID') & ev.canonical_event_id.ne('') & ~ev.materiality_status.eq('UNDERLYING_TRANSACTION_PREDATES_ENTRY_WINDOW') & ~ev.realization_status.str.contains('PROPOSAL|PETITION_PENDING|BOARD_APPROVED_TRANSACTION_PLAN',regex=True)
    if canonical:
        # A root can move under an explicit alternative; never compare blank IDs as identities.
        chosen=set()
        for _,g in ev[keep].groupby('underlying_event_id'):
            chosen.add(g.sort_values(['event_timestamp','event_id']).event_id.iloc[0])
        keep &= ev.event_id.isin(chosen)
    return keep

if __name__=='__main__':raise SystemExit('Run through run_e4.py to supply the validated price calendars.')
