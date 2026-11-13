"""Chronology traces from actual enumerated records, without inventing original orders."""
from common import *
from vdq import io

def main():
    p=io.population();rows=[]
    for r in p.itertuples():
        title=r.headline_or_description
        if not re.search(r'PKPU|Postponement of Debt Payment Obligations',title,re.I):continue
        case=re.search(r'(?:Case\s+(?:Number\s*)?|Perkara\s*)(\d+)',title,re.I)
        if not case:continue
        stage='PROCEDURAL_DISCLOSURE_ORDER_CONTENT_UNVERIFIED'
        if re.search(r'request of|petition|application',title,re.I):stage='APPLICATION_OR_REQUEST_NOTICE_NOT_GRANTED_ORDER'
        if re.search(r'decision|verdict|judgment',title,re.I):stage='DECISION_NOTICE_CONTENT_UNVERIFIED'
        rows.append(dict(event_id=r.event_id_v9,security_id=r.security_id,ticker=r.ticker,market=r.market,disclosure_date=r.event_date,
            event_timestamp=r.event_timestamp,title=title,case_number_from_title=case.group(1),case_year='UNVERIFIED',stage_from_metadata=stage,
            candidate_process_key=r.security_id+'|CASE_'+case.group(1),identity_reference_status='CANDIDATE_LINK_ONLY_FULL_CASE_YEAR_AND_ORIGINAL_REQUIRED',
            underlying_insolvency_order_status='NOT_ESTABLISHED_BY_PROCEDURAL_TITLE',earliest_qualifying_public_disclosure='',
            source_context_receipt='evidence/WSKT_INDEXED_PRIMARY_CONTEXT.json' if r.ticker=='WSKT' else ''))
    d=pd.DataFrame(rows).sort_values(['security_id','case_number_from_title','event_timestamp','event_id'])
    d['first_observed_in_entry_window']=d.groupby('candidate_process_key').disclosure_date.transform('min')
    d['observation_sequence_in_candidate_process']=d.groupby('candidate_process_key').cumcount()+1
    save(d,'outputs/E4_LEGAL_PROCESS_CHRONOLOGY_TRACE.csv')
    registry=read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv');source=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    candidates=[]
    for _,g in registry[registry.source_event_key.ne('')].groupby('underlying_event_id'):
        for r in g.sort_values(['event_timestamp','event_id']).itertuples():
            candidates.append(dict(event_id=r.event_id,underlying_event_id=r.underlying_event_id,source_event_key=r.source_event_key,disclosure_date=r.event_date,
                timestamp=r.event_timestamp,effective_session=r.effective_session,realization_status=r.realization_status,disclosure_role=r.disclosure_role,
                canonical_event_id=r.canonical_event_id,earliest_source_note=r.earliest_source_note,source_hash=r.source_hash))
    save(pd.DataFrame(candidates),'outputs/E4_SOURCE_BACKED_EVENT_STAGE_CHRONOLOGY.csv')
    log(f'Built {len(d)} procedural disclosure chronology rows and {len(candidates)} source-backed stage rows; uncertain case identities remain candidates.')

if __name__=='__main__':main()
