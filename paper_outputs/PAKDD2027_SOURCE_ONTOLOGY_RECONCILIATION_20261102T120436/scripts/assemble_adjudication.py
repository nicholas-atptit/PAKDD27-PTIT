"""Create a prioritized third-party worksheet; every adjudicator decision stays blank."""
import sys
sys.dont_write_bytecode=True
from common import *
from h4_contract import FINAL_FIELDS,POLICY_TOPICS,PRIMARY_CONCEPTS,CLAUSES
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter


def main():
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    pending=set(read(ROOT/'inputs/HUMAN_ADJUDICATION_REQUIRED.csv').packet_id)
    # The supplied task explicitly includes EA's rights implementation. Its NO
    # labels lie outside the old pending queue and must not be hidden.
    extra=set(z.loc[z.ticker.eq('EA')&z.official_title_verbatim.str.contains('Notification of Rights',regex=False),'packet_id'])
    scope=z[z.packet_id.isin(pending|extra)].copy()
    c=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv')
    # All saved conditions, including ablations, are real downstream dependencies.
    # Count distinct affected event paths; never use their return/duration values.
    base=c
    h1=base[base.condition.eq('H1_HUMAN_DECISIVE_CORRECTIONS')]
    h3=base[base.condition.eq('H3_HUMAN_UNCERTAINTY_SENSITIVITY_ALL_POSSIBLE')]
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    rows=[]
    for r in scope.to_dict('records'):
        eid=r['event_id'];pid=r['packet_id']
        dep=base[base.boundary_event_id.eq(eid)&base.outcome_eligible.eq('True')]
        dependents=set(dep.event_id)
        direct_h1=bool(((h1.event_id==eid)&h1.outcome_eligible.eq('True')).any())
        possible=bool(((h3.event_id==eid)&h3.outcome_eligible.eq('True')).any())
        docs=inv[inv.packet_id.eq(pid)&inv.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'])]
        item={k:r[k] for k in ['packet_id','event_id','market','ticker','date','official_title_verbatim',q(1),q(2),q(3),q(4),q(5),q(6),
                               q(1,2),q(2,2),q(3,2),q(4,2),q(5,2),q(6,2),'human_consensus','human_evidence_status','human_group']}
        item.update(prior_canonical_event_id=r['existing_canonical_event_group'],source_supported_identity_candidate=r['source_supported_human_canonical_id'],
                    ontology_clauses='MD:p1 MATERIAL_CHANGE; YAML:automatic_high_confidence; YAML:generic_category_label_is_sufficient; YAML:ambiguity_rule; PROTOCOL:Q1-Q5',
                    conflict_reason=r['adjudication_reason'] or 'EXPLICIT_TASK_CASE_REVIEW: underlying event and disclosure role were conflated',
                    source_document_hashes=';'.join(sorted(set(docs.sha256))),source_document_paths=';'.join(sorted(set(docs.path))),
                    source_urls=';'.join(sorted(set(docs.source_url))) or r['source_url'],
                    source_status='OFFICIAL_ORIGINAL_BYTES_RECOVERED' if len(docs) else 'DOCUMENT_ACQUISITION_PENDING',
                    underlying_event_relationship='ORIGINAL_Q5_GRAPH_CANDIDATE_ONLY: '+r[q(5)],
                    H1_outcome_member=direct_h1,H3_possible_outcome_member=possible,
                    dependent_path_count=len(dependents),dependent_event_ids=';'.join(sorted(dependents)),
                    dependency_conditions=';'.join(sorted(set(dep.condition))),
                    cohort_consequence='May change retained event or event-family membership' if direct_h1 or possible else 'Completeness/semantic dependency; no currently observed eligible path',
                    next_primary_consequence='Can change next-primary boundary of '+str(len(dependents))+' saved eligible paths; re-evaluate all same-security predecessors after final decisions',
                    proposed_alternatives='A: qualifying underlying event and initial disclosure; B: qualifying event but update/duplicate stage; C: separate material stage; D: nonqualifying/focal-ineligible record; E: unresolved source/context. No alternative selected.',
                    priority_band=1 if dependents else 2 if direct_h1 or possible else 3,
                    affected_path_count=len(dependents|({eid} if direct_h1 or possible else set())),
                    original_queue_member=pid in pending)
        # Final human fields intentionally not copied from consensus or AI labels.
        for f in FINAL_FIELDS:item[f]=''
        rows.append(item)
    out=pd.DataFrame(rows).sort_values(['priority_band','affected_path_count','packet_id'],ascending=[True,False,True],kind='stable')
    out.insert(0,'priority_order',range(1,len(out)+1))
    save(scope,'outputs/FINAL_ADJUDICATION_SCOPE.csv')
    save(out,'contracts/FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv')
    reg=c[c.condition.eq('B0_ORIGINAL_FROZEN')][['event_id','security_id','market','ticker','event_timestamp','headline','family']].copy()
    for name in ['final_registry_action','final_canonical_event_id','final_family','final_equity_path_eligible','source_evidence_sha256','human_approval_name','human_approval_timestamp','human_approval_rationale']:
        reg[name]=''
    save(reg,'contracts/FINAL_EVENT_REGISTRY_DECISIONS_TEMPLATE.csv')
    policies=pd.DataFrame([{'topic':topic,'decision_type':'','decision_text':'','author_name':'','approved_at_utc':'','approval_evidence_locator':''} for topic in POLICY_TOPICS])
    save(policies,'contracts/AUTHOR_INTERPRETATIONS_TEMPLATE.csv')
    (ROOT/'contracts/ADJUDICATOR_ATTESTATION_TEMPLATE.json').write_text(json.dumps({'adjudicator_name':'','independent_third_party_attestation':'','supplied_by':'','attested_at_utc':'','attestation_evidence_locator':''},indent=2),encoding='utf-8')
    # Allow authenticated source captures, never outcomes/price arrays, as semantic evidence.
    allowed=[]
    for r in z.itertuples():
        if r.local_source_file and (REPO/r.local_source_file).is_file():
            f=REPO/r.local_source_file;allowed.append({'event_id':r.event_id,'packet_id':r.packet_id,'path':str(f),'sha256':sha(f),'kind':'OFFICIAL_METADATA_CAPTURE'})
    for r in inv[inv.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'])].itertuples():
        allowed.append({'event_id':r.event_id,'packet_id':r.packet_id,'path':r.path,'sha256':r.sha256,'kind':r.artifact_kind})
    save(pd.DataFrame(allowed).drop_duplicates(),'evidence/ALLOWED_EVIDENCE_HASHES.csv')
    wb=Workbook();wb.remove(wb.active)
    instruction=wb.create_sheet('READ_ME')
    for line in [
        'Third-party adjudication packet; no final answers have been selected.',
        'First 145 pending records plus 2 explicitly requested EA rights-stage records; priorities use saved path dependencies, not outcome magnitudes.',
        'Original labels/notes are immutable and are not final adjudications. Q1 may conflate underlying qualification and initial-disclosure status.',
        'Complete the separate underlying event, role, focal entity, mentioned instrument, equity eligibility and canonical identity fields.',
        'A bond mentioned in an issuer credit event is not automatically the security analyzed. A follow-up NO does not negate the underlying event.',
        'Keep UNSURE unless genuine adjudication resolves it. Document availability does not itself resolve materiality or event-unit policy.',
        'Author interpretations and any policy amendments require explicit author evidence; no numerical threshold is supplied here.',
        'Do not send the supporting outputs to the original reviewers as a blinded validation packet. This is a third-party reconciliation packet.',
        'H4 requires completed packet adjudications plus a human-approved full 107-record registry census and any explicitly admitted new rows.',
        'Export adjudication, event_decisions and author_interpretations sheets as UTF-8 CSV derivatives; retain the completed XLSX unchanged. See export_completed_workbook.py.',
        'Use semicolons for multiple mentioned instruments, hashes, ontology clause IDs and author topic IDs. The contract_values sheet lists exact permitted values.',
        'No prices, MRL values, return magnitudes, AI provisional labels, or sealed-key judgments are included in the adjudication worksheet.'
    ]:instruction.append([line])
    instruction.column_dimensions['A'].width=135
    for row in instruction:
        row[0].alignment=Alignment(wrap_text=True,vertical='top')
        instruction.row_dimensions[row[0].row].height=34
    def sheet(name,df,editable=()):
        ws=wb.create_sheet(name);ws.append(list(df.columns))
        for row in df.itertuples(index=False,name=None):ws.append(list(row))
        ws.freeze_panes='F2';ws.auto_filter.ref=ws.dimensions
        for rr in range(2,len(df)+2):ws.row_dimensions[rr].height=75
        for cell in ws[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='17365D')
        for j,col in enumerate(df.columns,1):
            ws.column_dimensions[get_column_letter(j)].width=36 if col in editable else 26
            if col in ['official_title_verbatim','headline','conflict_reason',q(6),q(6,2),'proposed_alternatives','adjudicator_rationale']:ws.column_dimensions[get_column_letter(j)].width=65
            for rr in range(2,len(df)+2):
                cell=ws.cell(rr,j);cell.alignment=Alignment(vertical='top',wrap_text=True)
                cell.protection=Protection(locked=col not in editable)
                if col in editable:cell.fill=PatternFill('solid',fgColor='FFF2CC')
        # Protect originals against accidental editing; no password/security claim.
        ws.protection.sheet=True;ws.protection.autoFilter=False;ws.protection.sort=False
        return ws
    ws=sheet('adjudication',out,FINAL_FIELDS)
    es=sheet('event_decisions',reg,[c for c in reg if c.startswith(('final_','source_evidence','human_approval'))])
    ps=sheet('author_interpretations',policies,[c for c in policies if c!='topic'])
    support=z[['packet_id','event_id','market','ticker','date','official_title_verbatim',q(1),q(2),q(3),q(4),q(5),q(6),q(1,2),q(2,2),q(3,2),q(4,2),q(5,2),q(6,2)]]
    sheet('original_human_reference',support)
    sheet('source_documents',inv[[c for c in ['packet_id','artifact_kind','path','sha256','source_url','status','document_identity_status'] if c in inv]])
    pairs=read(ROOT/'outputs/QC4_NONMISSING_PAIR_DISCREPANCIES.csv')
    for col in ['final_pair_relation','adjudicator_name','adjudicator_rationale']:pairs[col]=''
    sheet('pair_review',pairs,['final_pair_relation','adjudicator_name','adjudicator_rationale'])
    enums={'adjudication_status':['FINAL','UNRESOLVED'],'underlying_event_qualifies':['YES','NO','UNSURE'],
           'issuer_focal':['YES','NO','UNSURE'],'equity_path_eligible':['YES','NO','UNSURE'],
           'disclosure_role':['INITIAL','FOLLOW_UP','DUPLICATE','DISTINCT_STAGE','ROUTINE','UNRESOLVED']}
    for col,values in enums.items():
        v=DataValidation(type='list',formula1='"'+','.join(values)+'"',allow_blank=True);v.errorTitle='Use a permitted category';v.showErrorMessage=True
        ws.add_data_validation(v);j=list(out).index(col)+1;v.add(f'{get_column_letter(j)}2:{get_column_letter(j)}{len(out)+1}')
    values=wb.create_sheet('contract_values')
    values.append(['frozen_concept','ontology_clause_id','author_topic'])
    for i in range(max(len(PRIMARY_CONCEPTS),len(CLAUSES),len(POLICY_TOPICS))):
        values.append([sorted(PRIMARY_CONCEPTS)[i] if i<len(PRIMARY_CONCEPTS) else '',sorted(CLAUSES)[i] if i<len(CLAUSES) else '',POLICY_TOPICS[i] if i<len(POLICY_TOPICS) else ''])
    for target,col in [(ws,'final_ontology_family'),(es,'final_family')]:
        headers=[c.value for c in target[1]];j=headers.index(col)+1
        dv=DataValidation(type='list',formula1="'contract_values'!$A$2:$A$15",allow_blank=True)
        target.add_data_validation(dv);dv.add(f'{get_column_letter(j)}2:{get_column_letter(j)}{target.max_row}')
    wb.save(ROOT/'PRIORITIZED_FINAL_ADJUDICATION.xlsx')
    schema={'version':'H4-FROZEN-POLICY-1.0.0','required_packet_ids':out.packet_id.tolist(),'final_fields':FINAL_FIELDS,
            'mandatory_original_registry_records':len(reg),'additional_registry_records':'Only original packet population IDs with explicit human admission and registered evidence',
            'no_defaults_for_final_decisions':True,'no_blank_canonical_identity_comparison':True,'required_author_interpretations':POLICY_TOPICS,
            'packet_schema':{'id':'packet_id','original_identity_and_reviewer_Q1_Q6':'immutable strings; original UNSURE retained',
                             'current_final_values':'all blank','ready_adjudication_status':'FINAL','ready_boolean_axes':['YES','NO'],
                             'disclosure_role':['INITIAL','FOLLOW_UP','DUPLICATE','DISTINCT_STAGE','ROUTINE'],
                             'mentioned_instruments':['SHARE','BOND','WARRANT','RIGHT','STAPLED','OTHER'],
                             'final_ontology_family':sorted(PRIMARY_CONCEPTS),'ontology_clause_ids':sorted(CLAUSES),
                             'multivalue_separator':';','approval_times':'UTC ISO8601; actual human evidence required'},
            'registry_schema':{'id':'event_id','actions':['KEEP_CANONICAL','LINK_UPDATE','EXCLUDE'],
                               'canonical_constraint':'Retained canonical self-target; update targets retained earlier-or-equal same-security canonical; exclude has no clustering prediction',
                               'source_constraint':'Hash registered to this event identity and bytes verified',
                               'new_admission_constraint':'Known frozen-window packet population identity with completed third-party adjudication'},
            'policy_schema':{'accepted_decision_type':'EXISTING_RULE_INTERPRETATION','POLICY_AMENDMENT':'BLOCKED_SEPARATELY_VERSIONED_PROTOCOL_REQUIRED',
                             'identity_assurance':'Supplied attestation and approval evidence, not machine authentication'},
            'output_contract':{'full_registry_and_timeline':'One row per census/admitted disclosure including exclusions',
                               'outcomes_and_outcome_cohort_parquet':'Only outcome-eligible canonical events after all historical technical gates',
                               'B0_B5C':'Historical copies, not recomputed','current_H4':'NOT_AVAILABLE; no empirical output'}}
    (ROOT/'contracts/H4_DATA_CONTRACT.json').write_text(json.dumps(schema,indent=2),encoding='utf-8')
    baseline=read(OLD/'FINAL_HUMAN_REFERENCED_RESULTS.csv')
    save(baseline[baseline.condition.isin(['B0_ORIGINAL_FROZEN','B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY'])],'outputs/HISTORICAL_B0_B5C_RETAINED.csv')
    print(json.dumps({'adjudication_rows':len(out),'original_pending':len(pending),'additional_explicit_EA_rows':len(extra),'all_final_fields_blank':bool(out[FINAL_FIELDS].eq('').all().all())}))

if __name__=='__main__':main()
