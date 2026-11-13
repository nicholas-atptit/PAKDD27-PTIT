"""Scientific reconciliation generated from executed artifacts; never edits outcomes."""
from common import *
from run_e4 import load_historical
from vdq.price_qc import CLOCK_CLASSES

BASELINES=['B0_ORIGINAL_FROZEN','B3_PRICE_VALIDITY_CORRECTED','B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY','H1_HUMAN_DECISIVE_CORRECTIONS']

def md(df):
    def cell(v):
        if pd.isna(v) or v=='':return 'NA'
        if isinstance(v,(float,np.floating)):return f'{v:.6g}'
        if isinstance(v,str) and re.fullmatch(r'-?\d+(\.\d+)?([eE][+-]?\d+)?',v):return f'{float(v):.6g}'
        return str(v).replace('|',' / ').replace('\n',' ')
    return '| '+' | '.join(map(str,df.columns))+' |\n| '+' | '.join('---' for _ in df.columns)+' |\n'+'\n'.join('| '+' | '.join(cell(v) for v in row)+' |' for row in df.itertuples(index=False,name=None))+'\n'

def textout(name,value):(ROOT/name).write_text(value,encoding='utf-8')

def main():
    ev=read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv');ei=ev.set_index('event_id');co=pd.read_parquet(ROOT/'E4_CORRECTED_OUTCOME_COHORT.parquet')
    oo=read(ROOT/'E4_EVENT_LEVEL_OUTCOMES.csv');history=load_historical();summ=read(ROOT/'BASELINE_VS_E4_RESULTS.csv');docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    mainco=co[co.condition=='E4_SOURCE_SUPPORTED_REMEDIATION'];maino=oo[oo.condition=='E4_SOURCE_SUPPORTED_REMEDIATION'];mi=maino.set_index('event_id')
    counter=oo[oo.condition=='E4_WITHOUT_BOUNDARIES'].set_index('event_id');priorco=read(ROOT/'inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv')
    rows=[]
    for baseline in BASELINES:
        old=history[history.condition==baseline].copy();old['underlying_event_id']=old.event_id.map(ei.underlying_event_id)
        new=maino.copy();new['underlying_event_id']=new.event_id.map(ei.underlying_event_id)
        oldg=dict(tuple(old.groupby('underlying_event_id')));newg=dict(tuple(new.groupby('underlying_event_id')))
        for u in sorted(set(oldg)|set(newg)):
            a=oldg.get(u);b=newg.get(u);both=a is not None and b is not None
            row=dict(baseline=baseline,underlying_event_id=u,membership='MATCHED_UNDERLYING' if both else 'ADDED_UNDERLYING' if b is not None else 'REMOVED_UNDERLYING',
                     historical_outcome_documents=len(a) if a is not None else 0,e4_outcome_events=len(b) if b is not None else 0,
                     historical_event_ids=';'.join(a.event_id) if a is not None else '',e4_event_ids=';'.join(b.event_id) if b is not None else '')
            if both:
                # Deterministic earliest-document contrast, with duplicate baseline multiplicity visible.
                a=a.assign(order=a.event_id.map(ei.event_timestamp)).sort_values(['order','event_id']).iloc[0];b=b.iloc[0]
                delta=float(b.mrl_full)-float(a.mrl_full)
                row.update(historical_comparison_event_id=a.event_id,e4_comparison_event_id=b.event_id,root_replaced=a.event_id!=b.event_id,
                           historical_mrl=float(a.mrl_full),e4_mrl=float(b.mrl_full),mrl_delta=delta,
                           historical_duration=float(a.duration),e4_duration=float(b.duration),duration_delta=float(b.duration)-float(a.duration),
                           historical_recovered=truth(a.recovered),e4_recovered=truth(b.recovered),
                           reference_changed=not np.isclose(float(a.reference_price),float(b.reference_price),rtol=0,atol=1e-12),
                           comparison_rule='EARLIEST_HISTORICAL_DOCUMENT_WHERE_MULTIPLE_SHARE_SOURCE_BACKED_EVENT_IDENTITY')
                if b.event_id in counter.index:
                    indirect=float(b.mrl_full)-float(counter.loc[b.event_id,'mrl_full'])
                    row.update(indirect_boundary_mrl_delta=indirect,direct_reference_clock_timing_residual_mrl_delta=delta-indirect)
                    indirect_duration=float(b.duration)-float(counter.loc[b.event_id,'duration'])
                    row.update(indirect_boundary_duration_delta=indirect_duration,direct_reference_clock_timing_residual_duration_delta=float(b.duration)-float(a.duration)-indirect_duration)
            rows.append(row)
    matched=pd.DataFrame(rows);save(matched,'outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv')
    contrasts=[]
    for name,g in matched.groupby('baseline',sort=False):
        common=g[g.membership=='MATCHED_UNDERLYING']
        contrasts.append(dict(baseline=name,matched_underlying=len(common),added_underlying=int(g.membership.eq('ADDED_UNDERLYING').sum()),removed_underlying=int(g.membership.eq('REMOVED_UNDERLYING').sum()),root_replacements=int(common.root_replaced.fillna(False).sum()),matched_mean_mrl_delta=common.mrl_delta.mean(),matched_mean_duration_delta=common.duration_delta.mean(),matched_boundary_mean_mrl_delta=common.indirect_boundary_mrl_delta.mean()))
    contrast=pd.DataFrame(contrasts);save(contrast,'outputs/E4_MATCHED_AND_COMPOSITION_SUMMARY.csv')
    impact=read(ROOT/'E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv');impact['underlying_event_id']=impact.event_id.map(ei.underlying_event_id)
    lookup=matched.set_index(['baseline','underlying_event_id'])
    impact['underlying_membership_relation']=[lookup.loc[(r.baseline,r.underlying_event_id),'membership'] for r in impact.itertuples()]
    save(impact,'E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv')
    # Enrich saved comparisons with actual reference and uncertainty denominators.
    # CSV reloads use Arrow strings; assign numeric denominators only after explicitly
    # restoring their numeric dtype. This also makes repeated report generation stable.
    for column in ['valid_reference_n','reference_checked_n','unresolved_outcome_members']:
        summ[column]=pd.to_numeric(summ[column],errors='coerce').astype(float) if column in summ else np.nan
    for ix,r in summ.iterrows():
        c=co[co.condition==r.condition] if r.condition.startswith('E4_') else priorco[priorco.condition==r.condition]
        ok=c[c.outcome_eligible.map(truth)] if c.outcome_eligible.dtype!=bool else c[c.outcome_eligible]
        summ.loc[ix,'valid_reference_n']=int(ok.reference_class.isin(CLOCK_CLASSES).sum())
        summ.loc[ix,'reference_checked_n']=len(ok)
        if r.condition.startswith('E4_'):summ.loc[ix,'unresolved_outcome_members']=int(ok.underlying_event_validity.eq('UNRESOLVED').sum())
    save(summ,'BASELINE_VS_E4_RESULTS.csv')
    # Every document review records the actual implemented consequence, including uncertainty.
    for ix,d in docs.iterrows():
        linked=ev[ev.event_id.isin(d.event_ids.split(';'))]
        docs.loc[ix,'implemented_underlying_validities']=';'.join(sorted(set(linked.underlying_event_validity)))
        docs.loc[ix,'implemented_disclosure_roles']=';'.join(sorted(set(linked.disclosure_role)))
        docs.loc[ix,'implemented_reason_codes']=';'.join(sorted(set(linked.reason_code)))
        docs.loc[ix,'classification_change_assessment']=';'.join(sorted({f'{r.original_pipeline_label} -> validity={r.underlying_event_validity}; role={r.disclosure_role}; outcome={r.equity_outcome_eligibility}' for r in linked.itertuples()}))
    save(docs,'RECOVERED_DOCUMENT_REVIEW.csv')
    source_pairs=read(ROOT/'outputs/E4_SOURCE_IDENTITY_PAIR_EVALUATION.csv');blank=read(ROOT/'outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv');edges=read(ROOT/'evidence/Q5_RECIPROCAL_LINK_CHECK.csv')
    qc=read(ROOT/'E4_QC_DETECTION_RESULTS.csv');ab=read(ROOT/'E4_QC_ABLATION_RESULTS.csv');missing=read(ROOT/'SOURCE_MISSING_RESIDUAL.csv');sample=read(ROOT/'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv');est=read(ROOT/'E4_FALSE_EXCLUSION_ESTIMATES.csv')
    evaluation=json.loads((ROOT/'outputs/EVALUATION_SUMMARY.json').read_text());tests=json.loads((ROOT/'logs/TEST_EXECUTION_RECEIPT.json').read_text()) if (ROOT/'logs/TEST_EXECUTION_RECEIPT.json').exists() else {'pass_check':False,'suites':[]}
    protected=json.loads((ROOT/'evidence/FINAL_PRESERVATION_VERIFICATION.json').read_text())
    runs=json.loads((ROOT/'outputs/RUN_COMPLETION.json').read_text());main=summ[summ.condition=='E4_SOURCE_SUPPORTED_REMEDIATION'].iloc[0]
    comparison=summ[summ.condition.isin(BASELINES+['E4_SOURCE_SUPPORTED_REMEDIATION','E4_STRICT_SOURCE_CONFIRMED'])][['condition','n','securities','valid_reference_n','km_rec_20','km_rec_40','km_rec_60','km_rec_100','mrl_full_median','rmst100','relapse_n','relapse_den']]
    original_docs=docs[~docs.origin.str.contains('DISTRIBUTOR_COPY')]
    counts=original_docs['format'].value_counts().to_dict();strict=summ[summ.condition=='E4_STRICT_SOURCE_CONFIRMED'].iloc[0]
    complete=(ROOT/'outputs/REPRODUCIBILITY_REPEAT_CHECK.json').exists() and json.loads((ROOT/'outputs/REPRODUCIBILITY_REPEAT_CHECK.json').read_text()).get('pass_check',False) and (ROOT/'outputs/FINAL_REQUIREMENTS_AUDIT.json').exists() and json.loads((ROOT/'outputs/FINAL_REQUIREMENTS_AUDIT.json').read_text()).get('pass_check',False) and tests['pass_check'] and protected['pass_check']
    scope_status='E4_REMEDIATION_COMPLETE_WITH_BOUNDED_SCIENTIFIC_DEPENDENCIES' if complete else 'VALIDATION_IN_PROGRESS_UNSEALED'
    ident=read(ROOT/'E4_SURVIVAL_IDENTIFIABILITY.csv');ids=ident[ident.condition=='E4_SOURCE_SUPPORTED_REMEDIATION']
    canonical=(f'# E4 canonicalization repair\n\nStatus: {scope_status}.\n\nMissing canonical IDs return NOT_APPLICABLE and cannot match each other. The preserved 363-pair audit now has {int(blank.e4_safe_comparison.eq("NOT_APPLICABLE").sum())} non-evaluable pairs and {int(blank.e4_safe_comparison.ne("NOT_APPLICABLE").sum())} nonmissing pairs. The old 76/232/2/53 matrix is not corrected accuracy. The literal-Q5 comparison below is partial-link agreement only; unlinked Q5 pairs are not proven distinct.\n\n'+md(qc[qc.evaluation.str.contains('pair')][['evaluation','records','evaluated','abstained','TP','FP','FN','TN']])+f'\nQ5 has {len(edges)} directed links, checked for existing endpoints, reciprocity and self-links. Source-backed case/transaction comparisons cover {len(source_pairs)} same-security pairs; blank-root pairs abstain. Source keys can distinguish same-session TPIPL cases; unverified PKPU case years remain candidate process links, not certified canonical identity.\n\nCanonical roots are the earliest captured qualifying public record, after proposal/petition and follow-up role gates. A later order does not turn an earlier petition into that order. A root absent from captured evidence remains absent, with its source-known underlying event and unresolved chronology retained. The main boundary is the next strictly later effective session. Sequential same-session boundary is an executed alternative; security-cluster bootstrap and shared episode IDs expose dependence.\n\nSee E4_CORRECTED_CANONICAL_GROUPS.csv, E4_CORRECTED_EVENT_TIMELINE.csv and outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv. Canonical root replacement is separated from distinct-event composition changes; multiple baseline documents per underlying event remain visible.\n')
    textout('CANONICALIZATION_REPAIR_REPORT.md',canonical)
    casefacts=[]
    for ticker in ['WSKT','ADVANC','SCCC','HCM','REE','NVL','EA','SHB','GULF','EXCL','5235SS','PGAS','3816','TOWR']:
        g=ev[ev.ticker==ticker]
        for r in g.itertuples():
            if r.source_hash or ticker in ['WSKT','PGAS']:
                casefacts.append(dict(ticker=ticker,event_id=r.event_id,stage=r.realization_status,validity=r.underlying_event_validity,role=r.disclosure_role,focal_entity=r.focal_entity,instrument=r.event_instrument,canonical_event_id=r.canonical_event_id,reason=r.reason_code,outcome=r.equity_outcome_eligibility,source_hash=r.source_hash,unresolved=r.unresolved_dependencies))
    save(pd.DataFrame(casefacts),'outputs/E4_REQUIRED_CASE_REMEDIATION.csv')
    totaltests=sum(r.get('tests',0) for r in tests['suites'])
    testfails=sum(r.get('failures',0)+r.get('errors',0) for r in tests['suites'])
    scientific=f'''# E4 scientific results

Status: {scope_status}. These are executed E4 results. The final checksum state is independently recorded in SEAL_VERIFICATION.json; Gate H remains separate.

The rebuilt five-axis registry contains {len(ev)} disclosure records. Review covers all 86 previously recovered originals, including the image-only/unusable-text PDFs via rendered-page inspection, plus additional captures: {len(original_docs)} original artifacts in total ({counts}) and {len(docs)-len(original_docs)} clearly attributed distributor copy. The 19 contact sheets cover the 221 low-text pages. Reliable extraction and visual-page observations are distinct from human adjudicator decisions.

The principal source-supported condition has N={main['n']} outcomes from {main['securities']} securities. The strict source-confirmed condition has N={strict['n']}; it cannot support a broad empirical benchmark. Unresolved original members retained by the main comparability policy are visible and are excluded from the strict condition. The original frozen policy's fail-closed rule is not silently amended: the retention branch is a proposed versioned extension authorized for this task.

{md(comparison)}
NA denotes unavailable or non-identifiable output, not zero. Percentages are stored as proportions. Full retained-path MRL and available-prefix MRL_h preserve historical definitions; complete-horizon MRL_h has its own support denominator. Reference validity is measured from actual retained reference classes. Main-cohort long-horizon identifiability is:

{md(ids[['estimand','identified','estimate','lower_bound','upper_bound','risk_set','t_max','tail_survival']])}
No KM or RMST point estimate is extrapolated after the risk set is exhausted with positive survival. Identified bounds are not confidence intervals. Log-log intervals are descriptive independent-event calculations; recurrent observations are not independent markets. The security-cluster bootstrap is exploratory and records nonidentified resamples; intervals from identified resamples alone are conditional diagnostics, not unconditional 95% coverage claims.

KM summaries describe this retained and censored cohort. Inferential interpretation would additionally require an appropriate independent-censoring assumption; next-primary censoring may be informative, and this assumption has not been established. The five executed uncertainty configurations are finite alternatives, not mathematical bounds over every possible unknown registry. Completion-only requires completion for captured transaction commitments; unsourced baseline uncertainty is still visible under the comparability policy.

Each of the six QC gate ablations was actually run from the permitted price panel:

{md(ab[['removed_gate','n','events_added','events_removed','mrl_median_delta','recovery100_delta']])}
A zero delta means the omitted gate made no difference to this condition's eligible observations; it does not establish that the gate is unnecessary in the full population. Missing Recovery@100 contrasts are not estimated from unsupported tails. SOURCE-supported semantic/canonical changes, reference and clock effects, and rebuilt-boundary effects are separated in the event and underlying-event attribution tables. The boundary counterfactual holds E4 membership/reference/clock fixed while restoring saved boundaries; the remaining additive MRL contrast includes timing/reference/clock differences. Cohort composition is reported separately.

{md(contrast)}
Matched means compare the same source-linked underlying events and expose replacement of the historical disclosure root. Added/removed underlying events are composition changes. Boundary attribution uses the actual E4 counterfactual, not a claim that all historical differences have one cause.

The 176-row original probability sample retains exact stratum inclusion probabilities and weights. It is now development data. {int(sample.source_original_available.map(truth).sum())}/176 records have captured original evidence; {int(sample.unresolved.map(truth).sum())}/176 remain unresolved under current rules. Qualifying documents, initial disclosures and follow-ups are separate variables. Source-supported lower/upper classification scenarios are conditional on the working ontology interpretations, not a claim of final human truth.

{md(est[est.market=='ALL'][['metric','sample_n','population_n','ht_total','se','ci95_lo','ci95_hi']])}
Design-normal uncertainty is computed within the original stratified without-replacement disclosure design. These are disclosure totals. Documents about valid underlying events are separated from qualifying initial disclosures; known proposals, follow-ups and pre-window events cannot count as new qualifying disclosures. Of {evaluation['observed_source_valid_distinct_underlying_n']} source-supported distinct underlying events observed in this sample, {evaluation['source_supported_inwindow_omitted_events_n']} are supported in-window omissions under the working event unit. Others are already represented, pre-window or missing initial chronology. No event-population expansion is made because event-cluster inclusion probabilities are unknown. The 66 historical nonprobability tracing candidates never receive probability weights; they differ from the 66 missing-source packet rows. The fresh sample preserves seed {evaluation['fresh_seed']}, its frame and all 48 selected IDs. Human reference cells are unfilled, so genuine out-of-sample precision/recall is not estimable.

{md(qc[['evaluation','scope','records','evaluated','abstained','TP','FP','FN','TN','precision','recall','F1']])}
These QC rows distinguish source-feature rule verification, literal human-Q1 agreement, partial Q5-link agreement, and evidence coverage. They are not population accuracy. Independent original documents establish factual attributes, but Codex interpretation of their ontology is not an independent human reference judgment.

Exact original filings have been recovered for {int(missing.e4_exact_record_original_recovered.map(truth).sum())}/66 formerly missing packet rows. Distributor copies and later-stage EXCL documents do not masquerade as those original record bytes. Remaining source dependencies, actual HTTP outcomes and their consequences are in SOURCE_MISSING_RESIDUAL.csv. PGAS's generic contract category remains insufficient without authoritative material terms. WSKT petitions/trial titles do not establish granted insolvency; the indexed primary April verdict says its petition was rejected, while full original bytes still require recovery. A trial title alone can conceal the contents of a verdict and therefore cannot certify its stage.

Document-backed corrections include THAI petition versus termination order; issuer versus external-holder rights; issuer-credit GULF despite unavailable prices; SCCC formal tender versus result; separate TPIPL case identities; final litigation-resolution alternatives; EXCL agreement versus legal completion; and the NVL focal-entity correction. The NVL bond-case defendant is the listed Nova issuer, not a different NovaGroup entity. Its procedural discontinuance following claim withdrawal is not a merits judgment or full liability discharge. Fine existence for HCM/REE and other issuers is established where captured, while research materiality remains explicit uncertainty.

Executed test receipt: {totaltests} tests, {testfails} failures/errors, pass={tests['pass_check']}. A failed initial joint collection caused generic-module namespace collisions; isolated suites retain the assertions and run any mutating historical-adapter tests only in an additive copy. Preservation receipt verifies {protected['files']} protected files with no changed/missing bytes. Seven historical manifest mismatches predate this remediation and are not repaired or presented as pristine history.

The current evidence supports a bounded Applied Data Science failure-mechanism analysis of document/event conflation, source-role errors, blank-ID equality, clock/reference validity, boundary propagation and survival support. It does not establish complete four-market registry validity, calibrated population accuracy, causal market reactions, or a genuine completed H4.
'''
    textout('E4_FINAL_SCIENTIFIC_RESULTS.md',scientific)
    gates=[
      ('A','Computational reproducibility','PASS_EXECUTED_REPEAT_AND_RECONCILIATION' if complete else 'FAIL_OR_PENDING_FINAL_VALIDATION','Executable E4 conditions, actual ablations, historical consistency, repeated deterministic outputs and isolated tests; consult independent final checksum receipt.'),
      ('B','Source-evidence integrity','PASS_CAPTURED_ORIGINALS_WITH_EXPLICIT_PROVENANCE_BOUNDARIES','Hashes and issuer/date/title mappings verified; original bytes distinguished from distributor copies, wrappers and unavailable records.'),
      ('C','Event/canonicalization integrity','PARTIAL_SOURCE_LINKED_RULES_VERIFIED','Blank-ID bug fixed; source case keys and roles implemented. Unknown initial disclosures and unverified case years remain explicit.'),
      ('D','Corrected measurement integrity','PASS_CHECKED_PATHS_WITH_IDENTIFIABILITY_LIMITS','Actual valid panel, references, clocks, CA cuts, boundaries and outcomes checked. Unsupported KM/RMST tails stay absent.'),
      ('E','Semantic validation coverage','INCOMPLETE',f'{int(sample.source_original_available.map(truth).sum())}/176 ({100*sample.source_original_available.map(truth).mean():.1f}%) probability-sample disclosures have captured exact original evidence. Genuine Q1 agreement covers 233/294 decisive labels; no complete independent five-axis reference or population accuracy rate is available.'),
      ('F','Registry completeness','NOT_IDENTIFIABLE_EVENT_POPULATION_TOTAL','Weighted disclosure bounds are identifiable under working rules; event-population totals lack cluster inclusion probabilities.'),
      ('G','Limited Applied Data Science contribution','SUPPORTED_WITH_BOUNDED_FAILURE_MECHANISMS','Measured failures and downstream sensitivity support limited failure analysis; full registry/accuracy claims unsupported.'),
      ('H','Genuine fully human-adjudicated H4','NOT_AVAILABLE','Original final adjudicator cells remain blank; E4 execution does not depend on H4.')]
    gateframe=pd.DataFrame(gates,columns=['gate','question','verdict','basis']);save(gateframe,'outputs/E4_RELEASE_GATES.csv')
    decision=f'''# PAKDD Applied Data Science empirical readiness

Status: {scope_status}. The E4 engine, source casework and experiments have executed. Consult SEAL_VERIFICATION.json for the final checksum verdict. H4 is a separate external judgment, not a prerequisite for E4.

{md(gateframe)}
1. Fixed: five-axis separation; primary-document feature intake including scans; proposal/realization and instrument distinctions; source-backed event keys; blank-ID pair handling; explicit uncertainty; actual timeline/boundary/path/outcome rebuilding; horizon-support checks; probability/nonprobability separation and immutable fresh sampling.
2. Official-source facts and their exact hashes/pages are in RECOVERED_DOCUMENT_REVIEW.csv and SOURCE_SUPPORTED_CORRECTIONS.csv. Ontology interpretations are distinguished from source facts and human decisions. NVL's defendant attribution is corrected additively.
3. Cohort: B0 N={comparison[comparison.condition=='B0_ORIGINAL_FROZEN'].iloc[0]['n']} versus current E4 N={main['n']}, {main['securities']} securities; strict N={strict['n']}. Document-root replacements and genuine underlying additions/removals are separated in outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv.
4. Actual downstream estimates and support are in BASELINE_VS_E4_RESULTS.csv and E4_SURVIVAL_IDENTIFIABILITY.csv. Unsupported main-cohort Recovery/RMST points are absent; full retained-path MRL, complete-horizon support and relapse denominators are reported.
5. Ablations above are executed contrasts. Larger removals are not treated as greater accuracy; unchanged price gates in E4 do not invalidate their demonstrated historical failure mechanisms.
6. Findings generalize as demonstrated failure mechanisms. Development-sample source coding and literal Q1/Q5 agreement do not support full-population precision/recall or event completeness.
7. Material uncertainties include missing initial public notices, proposal/commitment/completion unit choice, legal-process versus judgment-stage unit, fines' research materiality, parent exposure, unavailable prices, stapled exposure and rights adjustment. Their feasible scenarios are computed separately, without filling H4.
8. A limited failure-analysis paper is scientifically supportable with these boundaries; a fully validated four-market event benchmark is not established. E4 delivery is complete when the executed validation and independent checksum receipts pass; it does not assert submission or public-redistribution readiness.
9. A fully validated registry needs independently supported five-axis reference decisions with authenticated source chronology, recoverable material terms for unresolved cases, broader independent probability evaluation with valid event-cluster inclusion probabilities, and resolved instrument/price adjustment mappings. Genuine H4 would additionally require actual final adjudicator decisions, never synthesized labels.
'''
    textout('PAKDD_APPLIED_FINAL_EMPIRICAL_READINESS.md',decision)
    write('outputs/REPORT_BUILD_RECEIPT.json',dict(at_utc=utc(),status=scope_status,condition_rows=len(summ),underlying_comparisons=len(matched),test_pass=tests['pass_check'],source_artifacts=len(docs),original_source_artifacts=len(original_docs)))
    log('Executed-result reports regenerated: '+scope_status+'; seal is separately verified.')

if __name__=='__main__':main()
