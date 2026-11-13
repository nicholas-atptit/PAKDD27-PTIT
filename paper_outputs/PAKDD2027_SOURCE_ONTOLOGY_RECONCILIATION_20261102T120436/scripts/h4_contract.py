"""Explicit human/author input contract. Never generates adjudication decisions."""
from common import *

FINAL_FIELDS=['adjudication_status','underlying_event_qualifies','disclosure_role','issuer_focal',
              'mentioned_instruments','equity_path_eligible','final_ontology_family','canonical_event_id','evidence_sha256',
              'ontology_clause_ids','policy_decision_ids','adjudicator_name','adjudicated_at_utc','adjudicator_rationale']
ROLES={'INITIAL','FOLLOW_UP','DUPLICATE','DISTINCT_STAGE','ROUTINE'}
INSTRUMENTS={'SHARE','BOND','WARRANT','RIGHT','STAPLED','OTHER'}
PRIMARY_CONCEPTS={'BANKRUPTCY_OR_INSOLVENCY','PAYMENT_DEFAULT','FORMAL_TRADING_SUSPENSION','PLANT_FIRE_OR_EXPLOSION',
                  'FACTORY_OR_MINE_SHUTDOWN','FORMAL_MERGER_OR_TAKEOVER','REGULATORY_SANCTION_OR_PENALTY',
                  'MATERIAL_LITIGATION_JUDGMENT','MAJOR_ASSET_SALE_OR_ACQUISITION','RIGHTS_OFFERING','CAPITAL_REDUCTION',
                  'CREDIT_RATING_ACTION','MATERIAL_CYBER_BREACH','MAJOR_CONTRACT_GAIN_OR_TERMINATION'}
POLICY_TOPICS=['MATERIAL_CHANGE','EVENT_STAGE_UNIT','MENTIONED_VS_ANALYZED_INSTRUMENT','STAPLED_SECURITY_SCOPE',
               'SAME_SESSION_VS_UNDERLYING_EVENT','LEGAL_FOCAL_ENTITY']
CLAUSES={'MD_MATERIAL_CHANGE','YAML_EXPLICIT_CONCEPT','YAML_UNAMBIGUOUS_EVIDENCE','YAML_GENERIC_LABEL_INSUFFICIENT',
         'YAML_ROUTINE_EXCLUSION','YAML_AMBIGUITY_FAIL_CLOSED','MD_PRICE_INDEPENDENCE','PROTOCOL_REALIZED_ISSUER_EVENT',
         'PROTOCOL_Q3_FOCAL_ENTITY','PROTOCOL_Q4_INSTRUMENT','PROTOCOL_Q5_UNDERLYING_EVENT'}


def timestamp_valid(value):
    try:
        t=datetime.fromisoformat(value.replace('Z','+00:00'))
        return t.tzinfo is not None and t.utcoffset().total_seconds()==0
    except (ValueError,AttributeError):return False


def validate_evidence_binding(packets,registry,evidence):
    """A hash for another disclosure is not evidence for this event identity."""
    errors=[]
    binding=set(zip(evidence.event_id,evidence.sha256))
    for frame,key,col in [(packets,'event_id','evidence_sha256'),(registry,'event_id','source_evidence_sha256')]:
        if not {key,col}<=set(frame):continue
        for r in frame.to_dict('records'):
            for h in filter(None,r[col].split(';')):
                if (r[key],h) not in binding:errors.append(r[key]+': evidence hash not bound to this event')
    return errors


def validate_packets(df,original,allowed_hashes,approved_policy_ids):
    errors=[]
    if 'packet_id' not in df or not df.packet_id.is_unique:
        return ['Packet IDs missing/duplicated']
    if set(df.packet_id)!=set(original.packet_id):errors.append('Required packet identity set differs')
    missing=set(FINAL_FIELDS)-set(df)
    if missing:return errors+['Missing final fields: '+','.join(sorted(missing))]
    old=original.set_index('packet_id')
    for r in df.to_dict('records'):
        pid=r['packet_id']
        if pid not in old.index:continue
        for c in ['market','ticker','date','official_title_verbatim',*[q(n,rv) for rv in (1,2) for n in range(1,7)]]:
            if c not in r or r[c]!=old.loc[pid,c]:errors.append(pid+': original human/identity field changed: '+c)
        if r['adjudication_status']!='FINAL':errors.append(pid+': no FINAL third-party adjudication');continue
        for c in ['underlying_event_qualifies','issuer_focal','equity_path_eligible']:
            if r[c] not in {'YES','NO'}:errors.append(pid+': unresolved '+c)
        if r['disclosure_role'] not in ROLES:errors.append(pid+': unresolved disclosure role')
        if r['underlying_event_qualifies']=='YES' and r['final_ontology_family'] not in PRIMARY_CONCEPTS:errors.append(pid+': final concept is outside frozen ontology')
        if r['underlying_event_qualifies']=='NO' and r['equity_path_eligible']=='YES':errors.append(pid+': ineligible underlying event cannot be equity-outcome eligible')
        instruments=set(filter(None,r['mentioned_instruments'].split(';')))
        if not instruments or not instruments<=INSTRUMENTS:errors.append(pid+': invalid instrument values')
        hashes=set(filter(None,r['evidence_sha256'].split(';')))
        if not hashes or not hashes<=allowed_hashes:errors.append(pid+': source hash missing/not in evidence registry')
        pids=set(filter(None,r['policy_decision_ids'].split(';')))
        if not pids or not pids<=approved_policy_ids:errors.append(pid+': author interpretation reference absent/unapproved')
        for c in ['ontology_clause_ids','adjudicator_name','adjudicated_at_utc','adjudicator_rationale']:
            if not r[c].strip():errors.append(pid+': empty '+c)
        if not set(filter(None,r['ontology_clause_ids'].split(';')))<=CLAUSES:errors.append(pid+': unknown ontology clause ID')
        if not timestamp_valid(r['adjudicated_at_utc']):errors.append(pid+': invalid/non-UTC adjudication timestamp')
    return errors


def validate_cross_contracts(packets,registry):
    errors=[];rg=registry.set_index('event_id')
    for eid,g in packets.groupby('event_id'):
        for c in ['underlying_event_qualifies','issuer_focal','equity_path_eligible','canonical_event_id','final_ontology_family']:
            if g[c].nunique()>1:errors.append(eid+': packet aliases have conflicting final '+c)
        r=g.iloc[0]
        if eid in rg.index:
            e=rg.loc[eid]
            if r.underlying_event_qualifies=='NO' and e.final_registry_action!='EXCLUDE':errors.append(eid+': registry contradicts NO adjudication')
            if e.final_registry_action!='EXCLUDE':
                if r.underlying_event_qualifies!='YES':errors.append(eid+': registry retains nonaffirmative adjudication')
                if r.canonical_event_id!=e.final_canonical_event_id:errors.append(eid+': packet and registry canonical IDs differ')
                if r.final_ontology_family!=e.final_family:errors.append(eid+': final family differs')
                if r.equity_path_eligible!=e.final_equity_path_eligible:errors.append(eid+': equity eligibility differs')
    return errors


def validate_registry(df,original_registry,population,allowed_hashes):
    errors=[]
    fields={'event_id','final_registry_action','final_canonical_event_id','final_family','final_equity_path_eligible',
            'source_evidence_sha256','human_approval_name','human_approval_timestamp','human_approval_rationale'}
    if not fields<=set(df):return ['Missing registry contract fields']
    if not df.event_id.is_unique:return ['Duplicate event registry decision IDs']
    if not set(original_registry.event_id)<=set(df.event_id):errors.append('Original 107-record registry census incomplete')
    lookup=df.set_index('event_id')
    base=population.set_index('event_id_v9')
    old=original_registry.set_index('event_id')
    for r in df.itertuples():
        if r.event_id not in set(old.index)|set(base.index):errors.append(r.event_id+': unknown population identity');continue
        if r.final_registry_action not in {'KEEP_CANONICAL','LINK_UPDATE','EXCLUDE'}:
            errors.append(r.event_id+': no final registry action');continue
        if r.final_equity_path_eligible not in {'YES','NO'}:errors.append(r.event_id+': equity eligibility unresolved')
        if r.final_registry_action!='EXCLUDE':
            target=r.final_canonical_event_id
            if not target or target not in lookup.index:errors.append(r.event_id+': canonical identity missing');continue
            if lookup.loc[target,'final_registry_action']!='KEEP_CANONICAL':errors.append(r.event_id+': canonical target not retained canonical')
            if lookup.loc[target,'final_family']!=r.final_family:errors.append(r.event_id+': group family differs from canonical target')
            if r.final_registry_action=='KEEP_CANONICAL' and target!=r.event_id:errors.append(r.event_id+': canonical row must target itself')
            if r.final_registry_action=='LINK_UPDATE' and target==r.event_id:errors.append(r.event_id+': update cannot target itself')
            if r.final_family not in PRIMARY_CONCEPTS:errors.append(r.event_id+': final family outside frozen ontology')
            def meta(e): return old.loc[e] if e in old.index else base.loc[e]
            a,b=meta(r.event_id),meta(target)
            if a.security_id!=b.security_id:errors.append(r.event_id+': canonical target crosses security')
            if pd.Timestamp(b.event_timestamp)>pd.Timestamp(a.event_timestamp):errors.append(r.event_id+': canonical target later than disclosure')
        if not set(filter(None,r.source_evidence_sha256.split(';')))<=allowed_hashes or not r.source_evidence_sha256:
            errors.append(r.event_id+': source evidence not registered')
        if not all([r.human_approval_name,r.human_approval_timestamp,r.human_approval_rationale]):errors.append(r.event_id+': registry assembly not human-approved')
        if not timestamp_valid(r.human_approval_timestamp):errors.append(r.event_id+': invalid/non-UTC registry approval timestamp')
    return errors


def validate_policy(df,attestation):
    errors=[];approved=set()
    required={'topic','decision_type','author_name','approved_at_utc','decision_text','approval_evidence_locator'}
    if not required<=set(df):return ['Missing author interpretation contract fields'],approved
    if not df.topic.is_unique or set(df.topic)!=set(POLICY_TOPICS):errors.append('Author topic identity set differs/duplicates')
    for r in df.to_dict('records'):
        if r.get('decision_type')=='POLICY_AMENDMENT':
            errors.append(r.get('topic','')+': amendment requires a separately versioned scientific protocol; frozen-policy H4 cannot silently apply it')
        if r.get('decision_type')=='EXISTING_RULE_INTERPRETATION' and r.get('author_name') and timestamp_valid(r.get('approved_at_utc')) and r.get('decision_text') and r.get('approval_evidence_locator'):
            approved.add(r['topic'])
    if not set(POLICY_TOPICS)<=approved:errors.append('Required author interpretation decisions incomplete')
    if attestation.get('independent_third_party_attestation')!='YES' or not all(attestation.get(k) for k in ['adjudicator_name','supplied_by','attestation_evidence_locator']) or not timestamp_valid(attestation.get('attested_at_utc','')):
        errors.append('Genuine third-party adjudication attestation not supplied')
    return errors,approved
