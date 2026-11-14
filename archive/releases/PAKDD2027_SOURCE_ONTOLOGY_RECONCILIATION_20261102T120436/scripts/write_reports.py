"""Evidence-bound reports; facts and unresolved alternatives, never final labels."""
import sys
sys.dont_write_bytecode=True
from common import *
import platform
import importlib.metadata as im
import xml.etree.ElementTree as ET


def mdtable(df):
    def fmt(v):return str(v).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(map(fmt,df.columns))+' |','|'+'---|'*len(df.columns)]+['| '+' | '.join(map(fmt,r))+' |' for r in df.itertuples(index=False,name=None)])


def write(name,text):
    (ROOT/name).write_text(text.strip()+'\n',encoding='utf-8')


def main():
    recovery=json.loads((ROOT/'evidence/SOURCE_RECOVERY_SUMMARY.json').read_text(encoding='utf-8'))
    graphsummary=json.loads((ROOT/'outputs/DUPLICATE_GRAPH_SUMMARY.json').read_text(encoding='utf-8'))
    planning=json.loads((ROOT/'outputs/INDEPENDENT_SAMPLE_PLAN_SUMMARY.json').read_text(encoding='utf-8'))
    integ=json.loads((ROOT/'outputs/PROTECTED_INPUT_INTEGRITY.json').read_text(encoding='utf-8'))
    h4=json.loads((ROOT/'outputs/H4_CONTRACT_VALIDATION.json').read_text(encoding='utf-8'))
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    manual=read(ROOT/'MANUAL_SOURCE_ACQUISITION_QUEUE.csv')
    acq=read(ROOT/'evidence/ACQUISITION_RESULTS.csv')
    strata=read(ROOT/'outputs/INDEPENDENT_REJECTED_SAMPLE_PLAN.csv')
    packets=read(ROOT/'contracts/FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv')
    j=ET.parse(ROOT/'logs/reconciliation_tests.xml').getroot()
    suites=list(j.iter('testsuite'));tests=sum(int(s.attrib['tests']) for s in suites);failed=sum(int(s.attrib.get('failures',0))+int(s.attrib.get('errors',0)) for s in suites)
    qa=f'{tests} new task-specific tests passed; {failed} failures/errors in the final receipt'
    docp=set(inv.loc[inv.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT']),'packet_id'])
    observations=json.loads((ROOT/'config/source_observations_v1.json').read_text(encoding='utf-8'))['observations']
    facts=[]
    for o in observations:
        candidates=inv[inv.sha256.eq(o['source_sha256'])&inv.artifact_kind.eq('OFFICIAL_ORIGINAL_PDF')]
        source=candidates.iloc[0]
        facts.append({'Packets':';'.join(o['packet_ids']),'Source':f"[{o['source_sha256'][:12]}]({Path(source.path).relative_to(ROOT).as_posix()}) p{o['pages']}",'Directly observed fact':o['fact'],'Remaining judgment':o['remaining_question']})
    save(pd.DataFrame(facts),'outputs/SOURCE_FACT_OBSERVATIONS.csv')
    clauses=[
      ('MD_MATERIAL_CHANGE','Frozen Markdown paragraph 1','Contemporaneously documented firm-specific material change; price outcomes forbidden'),
      ('YAML_EXPLICIT_CONCEPT','automatic_high_confidence.qualifying_concepts','One of the 14 listed concepts, with its material/major qualifiers where present'),
      ('YAML_UNAMBIGUOUS_EVIDENCE','automatic_high_confidence.evidence_required','Authoritative title or metadata must be unambiguous; body needed when title is ambiguous'),
      ('YAML_GENERIC_LABEL_INSUFFICIENT','automatic_high_confidence.generic_category_label_is_sufficient','false; category labels alone do not establish facts'),
      ('YAML_ROUTINE_EXCLUSION','routine_or_rejected','Eight routine classes explicitly excluded'),
      ('YAML_AMBIGUITY_FAIL_CLOSED','ambiguity_rule','Context review; unresolved NOT_ASSESSABLE and primary=false'),
      ('MD_PRICE_INDEPENDENCE','Frozen Markdown paragraph 1 and YAML price_outcomes_permitted','No returns, recovery, drawdown or significance in semantic decisions'),
      ('PROTOCOL_REALIZED_ISSUER_EVENT','Human protocol Q1','Realized issuer-level event; does not define a universal announcement-versus-completion unit'),
      ('PROTOCOL_Q3_FOCAL_ENTITY','Human protocol Q3','Issuer itself versus subsidiary/insider/third party'),
      ('PROTOCOL_Q4_INSTRUMENT','Human protocol Q4','Ordinary share question; distinct from a bond/right mentioned in an issuer announcement'),
      ('PROTOCOL_Q5_UNDERLYING_EVENT','Human protocol Q5','Same underlying event includes notices, offers, results and clarifications')]
    save(pd.DataFrame(clauses,columns=['clause_id','exact_location','meaning']),'outputs/ONTOLOGY_CLAUSE_INDEX.csv')
    chain=[
      ('CHAIN-NVL-AWARD','HA-0006;HA-0016','NVL','Issuer letter 71/2025-CV-NVLG dated 13 March 2025 and referenced award 55/23 HCM dated 11 March 2025','No exact URL established in current recovered letter','Conditional: required if initial underlying-dispute identity/timestamp is selected; current issuer court-outcome letter is recovered'),
      ('CHAIN-NVL-ORDER','HA-0006;HA-0016','NVL','Full Court Decision 233/2025/QD-PQTT dated 29 July 2025','No exact public URL established','Conditional: full order needed if the issuer summary does not answer the adjudicator legal-stage/focal-exposure question'),
      ('CHAIN-EA-DECISION','HA-0047;HA-0133','EA','Board proposal dated 2 December 2024 and EGM approval or rejection dated 7 January 2025','Use SET/issuer historical search; do not invent a document URL','Conditional: distinguish initial proposal, conditional implementation and later approval. Current 25 December letter is recovered'),
      ('CHAIN-SHB-INITIAL','HA-0071;HA-0088','SHB','Initial board/shareholder/regulatory decision for the rights offering implemented in SHB2382/2026/CV-SHB','Use HOSE/SHB earlier-event search; exact initial decision not established here','Conditional: required to establish earliest qualifying disclosure rather than implementation date'),
      ('CHAIN-ADVANC-EARLIER','HA-0157;HA-0158','ADVANC','Earlier arbitration award and 20 December 2023 court stage referenced by AIS-CP010/2024','No exact URLs established','Conditional: if the underlying-dispute unit is chosen; current final-court disclosure is recovered')]
    save(pd.DataFrame(chain,columns=['dependency_id','packet_ids','ticker','required_document_identity','known_locator_status','condition']),'MANUAL_EVENT_CHAIN_DEPENDENCIES.csv')

    write('ONTOLOGY_CONSISTENCY_AUDIT.md',f'''
# Frozen ontology and source reconciliation

Status: source facts and rule boundaries audited; final human classification remains pending. No new AI adjudication labels or numerical materiality thresholds were generated.

Both frozen files are controlling evidence: [Markdown](inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md) SHA-256 `{sha(ROOT/'inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md')}` and [YAML](inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml) SHA-256 `{sha(ROOT/'inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml')}`. Exact byte matches to the repository originals passed. The separate [human protocol](inputs/HUMAN_ADJUDICATION_PROTOCOL.md) is also preserved.

The Markdown explicitly requires a **material change**. The YAML lists qualifying concepts and unambiguous authoritative evidence, but contains **no monetary or financial-ratio cutoff**. Reading the YAML alone and treating every sanction as necessarily material was an incomplete interpretation. A small-fine NO can reflect a legitimate qualitative application of the Markdown; the amount alone establishes neither inclusion nor exclusion. Existing human labels remain intact.

## Separate decisions

| Axis | Question and evidence | Relationship to other axes |
|---|---|---|
| Underlying event qualification | Is there a documented material firm-specific change in a listed concept? Use decision/contract/court facts and authoritative context. | Does not require every notice about the event to be an initial shock. |
| Disclosure role | INITIAL, FOLLOW_UP, DUPLICATE, DISTINCT_STAGE or ROUTINE? Establish chronology and named transaction/case. | A result/update NO does not negate the underlying event. |
| Focal entity | Which exact legal entity is sanctioned, contracting, defaulting or litigating? Identify parent/subsidiary and consolidated exposure. | A ticker on a covering disclosure does not establish the defendant or economic incidence. |
| Mentioned instrument | SHARE, BOND, WARRANT, RIGHT, STAPLED or OTHER, possibly several. | A debt rating or share-subscription right mentioned is different from the security whose price path is studied. |
| Equity-path eligibility | Is the event relevant to the in-scope listed security, and are permitted price lineage, timing, reference and corporate-action gates satisfied? | A qualifying underlying event can be retained as a boundary while its own outcome is ineligible. |
| Realization and materiality | Identify what actually happened: filed petition, signed agreement, approval, completion, final judgment, sanction, implementation. Assess change without prices. | A signed formal agreement is a realized signing; future transaction completion is another stage. Neither universal inclusion nor exclusion follows from the word proposed. |

## Traceable clause index

{mdtable(pd.DataFrame(clauses,columns=['Clause ID','Location','Application']))}

These clause IDs are audit locators, not edits to the frozen text. The workbook's final clause and policy references remain blank.

## Interpretation versus amendment

| Issue | Existing-rule interpretation that can be recorded | Amendment requiring explicit author approval and a new scientific version |
|---|---|---|
| Materiality | Apply the frozen qualitative material-change requirement using documented exposure, consequence and context. | Introduce a new amount, percentage-of-assets/revenue or other numerical cutoff; remove the material-change requirement. |
| Realization/stages | Specify how a formal signed agreement, board action or final judgment implements the existing event concept, with source chronology. | Redefine every proposal, completion or procedural update as a new primary event irrespective of material change. |
| Instrument | Distinguish issuer-level information from the bond/right/warrant merely mentioned. | Expand the analyzed security universe or create a new price-adjustment method. |
| Stapled securities | Establish whether 5235SS was already an in-scope instrument and reconcile that fact with the ordinary-share wording in Q4. | Extend a previously ordinary-share-only population to stapled securities without a versioned scope change. |
| Focal entity | Assess documented economic exposure of the listed issuer to a subsidiary event. | Blanket admission/exclusion of all subsidiaries without exposure evidence. |
| Canonicalization | Separate named underlying cases from procedural stages and same-session analytical buckets. | Change C2 or other clustering rules silently, or tune them to recovery outcomes. |

Six author interpretation topics are supplied as blank records in the workbook. No author choice or amendment has been presumed. A recorded interpretation needs its frozen-clause basis, scope, rationale, author, UTC time and approval evidence. The H4 adapter rejects POLICY_AMENDMENT rather than silently executing it as frozen-policy H4.

## Requested case investigations

| Case | Source finding | Still required; no final answer selected |
|---|---|---|
| HCM HA-0240 / HA-0108 | Original sanction: VND65m + VND60m, total VND125m, late reporting/disclosure. | Qualitative material change; do not manufacture a numerical cutoff or override the original NO. |
| REE HA-0114 / HA-0014 | Original customs decision: VND2,125,200 fine; VND10,626,000 tax underdeclared, already paid. | Material exposure and stage application, independently of whether the case improves an outcome. |
| GULF HA-0086 | SET attachment explicitly reports corporate A+ to AA- and debenture A to AA-. | Q4 NO cannot alone veto issuer-level information. H1 still has no permitted GULF price series and no outcome; source semantics do not cure price lineage. |
| WSKT HA-0042 / HA-0271 (case 391), HA-0137 and HA-0203 (case 390), HA-0162 and HA-0286 (case 116), HA-0259 / HA-0290 (case 117) | PKPU/court titles and attachment metadata are present; IDX returned an access block. | Original petitions/orders, case identity, legal status and actual issuer consequence. Different case numbers are not automatically one event. No PDF or realization finding has been invented. |
| SCCC HA-0167 and HA-0181 | Board/tender decision and later tender result are both recovered. | Underlying acquisition qualification and disclosure role must be separate. Rejecting a result as a new shock does not invalidate the acquisition. |
| NVL HA-0006 / HA-0016 | Issuer letter describes refusal to annul a subsidiary arbitration award and cites an earlier March disclosure. | Underlying dispute versus material finality stage; full order/prior letter conditional on event unit. HA-0129 names Nova Group rather than the listed issuer's full legal name, requiring exact focal exposure. |
| ADVANC HA-0157 / HA-0158 | Final appeal dismissal removes the additional payment obligation described in the letter. | Earlier dispute versus final court stage; do not equate shared litigation history with duplicate information. |
| EA HA-0047 / HA-0133 | 25 December letter expressly says the proposed rights issue/warrants remain subject to 7 January approval. | Distinguish the initial proposal, implementation notice and later approval. Both original Q1 NOs remain NO. These two explicit task cases were added to the 145-row queue without changing labels. |
| SHB HA-0071 / HA-0088 | Original notice supplies ordinary-share rights terms and record date. | Initial authorization/decision versus implementation; terms availability does not authorize an adjustment or outcome admission. Insider ESOP-right filings elsewhere remain separate records. |
| EXCL HA-0034 | Original XL joint release identifies a definitive signed merger agreement and distinguishes later completion. | Formal announcement versus completion unit and issuer scope. The earlier generic category title alone was inadequate. |
| KLCCP HA-0099, ticker 5235SS | An indexed issuer press-release locator is known; direct retrieval failed. | Original bytes remain unavailable here; search snippets and third-party summaries are not archived originals. Require the actual agreement/announcement and the stapled-security scope decision. |

The final access pass additionally recovered **eight Hap Seng issuer HTML announcements and its 28 April 2026 circular**. These are original issuer publications, distinct from navigation pages. The February Met 3 notices separately identify unconditional status and completion; the 4 March 2026 winding-up notice explicitly states no material group earnings/net-asset effect. These facts inform the stage/materiality questions but are not newly assigned event labels.

Publication instant is also separate from the letter date or packet date label. For all 39 HOSE API-linked packet rows, record ID/title/ticker match and epoch decoding agrees exactly with the preserved population timestamp. In 13 rows the decoded exchange-local calendar date differs from the packet date label. The historical engine already uses the timezone-bearing event_timestamp; the audit changes neither that timestamp nor the effective-session rule. See [timestamp-axis audit](evidence/SOURCE_TIMESTAMP_AXIS_AUDIT.csv). A PDF's printed date must not replace its public disclosure clock.

## Inspectable factual observations

The following observations record document facts only. They are not a third reviewer, consensus replacement, final PRIMARY/NO labels, or automatic registry edits. Visual observations use actual embedded page images; no OCR text or source document was synthesized.

{mdtable(pd.DataFrame(facts))}

For HTML identity checks see [verified_html_documents.csv](config/verified_html_documents.csv); for source paths and acquisition provenance see [inventory](DOCUMENT_EVIDENCE_INVENTORY.csv). A public HTTPS official-origin chain and hash establish the captured bytes and their provenance. No digital-signature authentication, legal certification or proof of reviewer reading is claimed.
''')

    write('DUPLICATE_GRAPH_VALIDATION.md',f'''
# QC4 pair and underlying-event graph validation

The reported TP=76, FP=232, FN=2, TN=53 is exactly reproduced from the original 107 registry packet rows and their saved corrected canonical IDs. Its prediction construction is invalid for excluded records: empty canonical IDs were compared with `==`, making two exclusions appear to be one predicted cluster.

| Pair set | N | TP | FP | FN | TN | Meaning |
|---|---:|---:|---:|---:|---:|---|
| Original naive same-security pairs | 363 | 76 | 232 | 2 | 53 | Reproduction of the historical defect |
| Both canonical IDs nonmissing | 53 | 16 | 1 | 2 | 34 | Descriptive comparison to literal Q5 closure, not final accuracy |
| One or both canonical IDs missing | 310 | — | — | — | — | Not applicable as a clustering prediction |

Among 49 registry records with blank corrected canonical IDs, 291 same-security pairs have **both** IDs blank. They account for 60 phantom TPs and **231 of the 232 apparent FPs**. A further 19 pairs have only one blank. All 310 are excluded from the applicable clustering comparison, with an explicit NOT_APPLICABLE status rather than a negative prediction. Removing only both-blank pairs would still be incorrect.

## Pair construction and Q5 meaning

The reconstruction enumerates every unordered pair of distinct REGISTRY_107 packet rows sharing security_id, once. There are no cross-security comparisons or self-pairs. All 294 packet rows are retained when reconstructing human links, including the probability sample and traced first disclosures, so transitive links through an out-of-registry packet are not lost. Packet aliases are distinct packet rows but map to 286 unique population records; the eight repeated identities are not eight additional underlying events.

The raw Q5 graph contains 226 directed links, 113 undirected edges, **zero unreciprocated links**, zero self-links and zero cross-security links. Its transitive closure has 230 packet components and exactly matches the preserved human_group column. Reviewer 1 and reviewer 2 supplied identical Q5 strings. Reciprocal/transitive closure is a graph operation; it does not prove that a broad court or transaction process is one material information event.

Q5 asked for the same underlying event and explicitly included notices, offers, results and clarifications. It did **not** ask the reviewers to label every unlinked pair DISTINCT. Thus absence of a link is an incomplete reference relation, not verified negative gold. The 16/1/2/34 table cannot be advertised as final precision/recall, and its dependent pairs do not support independent-binomial confidence intervals.

## Three nonmissing discrepancies

| Pair | Observed issue | Required human/policy decision |
|---|---|---|
| TPIPL HA-0044 / HA-0190, 21 August 2025 | C2 groups the same effective session. Titles identify Sor Wor 1/2560 (Red 6/2562) versus Sor Wor 4/2559 (Red 7/2562) and 6/2559 (Red 8/2562). Literal Q5 does not link the pair. | Separate underlying court-case identity from one-session price-path bundling. Source case numbers rebut identity-by-session alone; final material-stage unit remains unadjudicated. |
| YTLPOWR/6742 HA-0183 / HA-0097 | Q5 links trading suspension and the later acquisition/MTO process; the saved machine map separates them. Original Bursa documents are missing here. | Same transaction process can contain a separate realized trading interruption and formal takeover information. Need original documents and event-stage rule. |
| THAI petition / rehabilitation termination | Q5 joins a rehabilitation process across petition and final court outcome; machine separates the stages. | Determine whether the new legal consequence is a distinct primary stage, rather than forcing process identity to equal disclosure duplication. |

Exact packet IDs/titles for every pair, including the THAI pair, are in [QC4_NONMISSING_PAIR_DISCREPANCIES.csv](outputs/QC4_NONMISSING_PAIR_DISCREPANCIES.csv) and the workbook's blank pair_review sheet. No final pair relation is filled.

SCCC results, EA implementation and similar follow-ups require two answers: underlying qualification and disclosure role. A rejected follow-up cannot be used to delete its underlying qualifying event without separate evidence. If the initial source lies outside the sampled packet, it must be traced, not treated as nonexistent.

## Acceptance and scope

Prediction-construction defect: **RESOLVED** in this additive audit. Original files are unchanged. Reference completeness, stage unit and remaining pair adjudication: **PENDING**. C1–C6 and their parameters were not revised; no downstream experiment was rerun. The new workbook ranks dependencies using saved event/boundary membership only, never return, MRL, duration, recovery or significance.

Executable reconstruction: `python -B scripts/validate_graph.py`. Row-level evidence is [all pairs](outputs/QC4_ALL_SAME_SECURITY_PAIRS.csv), [direct links](outputs/Q5_DIRECTED_LINK_RECONSTRUCTION.csv), [components](outputs/Q5_GRAPH_COMPONENTS.csv) and [summary](outputs/DUPLICATE_GRAPH_SUMMARY.json). The regression tests independently reconstruct counts from the rows and forbid blank-ID equality.
''')

    plan_table=strata[['market','stratum','original_N_h','original_n_h','original_inclusion_probability','remaining_N_h','planned_new_document_n_h']]
    write('REVISED_EVALUATION_PROTOCOL.md',f'''
# Evidence-ready evaluation protocol, version 1.0.0

Status: executable planning calculations completed; no new sample drawn, labels generated or unchanged experiment rerun. This is a proposed prospective design requiring an author-approved protocol and frozen rule version before collection.

## Units, labels and targets

Preserve all 294 original packet decisions and notes for both reviewers, including every UNSURE. The historical 176-row rejected-disclosure probability sample is one fixed sample from 25,550 rejected disclosures in 12 market × detector strata. The 107 registry records and 11 traced first disclosures are different selection mechanisms; the 66 separately traced completeness candidates in the historical closeout are also nonprobability follow-up. None may be pooled unweighted as 294 independent event truths.

Collect distinct human fields for (1) underlying material-event qualification, (2) initial/update/duplicate/distinct-stage role, (3) focal legal entity and economic exposure, (4) mentioned instruments, (5) studied-equity scope/eligibility, and (6) canonical underlying event and information stage. Record a separate source-availability status and evidence basis. A source-inaccessible or genuinely unresolved record stays UNKNOWN/NOT_ASSESSABLE; it is neither an observed NO nor a verified zero miss.

Report four estimands separately: document-level routine/primary-information classification; document-level initial-primary recall; event-cluster detection/completeness; and event-stage canonicalization accuracy. Equity price-path coverage is a later technical estimand, not semantic accuracy. A follow-up can identify a qualifying event without being an omitted initial primary.

## Preserve the original sampling design

For each original rejected document i in stratum h, retain π_i=n_h/N_h and w_i=N_h/n_h from the sealed strata/key, with identities retained in [inputs](inputs/ORIGINAL_HELDOUT_SAMPLE_KEY.csv). For an adjudicated document outcome y_i, the stratified HT total is Σ_h (N_h/n_h)Σ_i y_i. Use the original SRS-without-replacement design/FPC, not a convenience-sample binomial error bar. Report decisive-source coverage and identification bounds in parallel: weighted affirmative findings versus affirmative plus unresolved findings. These are classification uncertainty bounds, not sampling confidence limits. Because original Q1 can conflate underlying qualification and disclosure role, do not relabel its NOs automatically to estimate missed underlying events.

Distinct-event totals cannot be inferred by treating disclosure rows or Q5 components as equal-probability event observations. If a fully enumerated event cluster g has k_gh disclosure records in stratum h, its inclusion probability under independent stratum SRS is π_g = 1 − Π_h [C(N_h−k_gh,n_h)/C(N_h,n_h)]. It requires complete cluster membership and stage definitions. If these are unavailable, event-level HT completeness is **NOT_IDENTIFIED**. Do not divide weighted missed disclosures by the average observed cluster size.

## Leakage boundary

The human labels, source conflicts and Q5 links have now been inspected for development. Any semantic, instrument or canonicalization rule revised using them makes the previous held-out set a development/reconciliation set for that revised rule. It may still describe the **unchanged frozen historical rule**, with unresolved labels and selection limits disclosed; it is not an untouched test of the revised system. This audit corrects pair construction but does not revise a QC rule or produce a new held-out performance result.

Before new evaluation: freeze ontology interpretation/amendment status, all rules/parameters/code, input population, grouping/unit protocol, sampling seed, success thresholds, estimands, weights and analysis code hashes. Independent reviewers receive source-only packets without prices, predictions, old labels, priorities based on realized outcomes or expected improvements. An independent custodian holds predictions and the key until labels and adjudications are locked. Author interpretation must precede the new labels. Any subsequent rule tuning requires another untouched test wave.

## Additional sample A: probability audit of the rejected remainder

The 176 originally selected documents leave 25,374 records. A concrete planning target is to rule out a missed-document rate of 1% or more **in each remainder stratum**, using one-sided familywise α=.05 and α_h=.05/12. For K_h=ceil(.01×remaining_N_h), choose the smallest fresh n_h such that P(X=0)=C(N_h−K_h,n_h)/C(N_h,n_h)≤α_h. The exact finite-population calculation uses [SciPy hypergeom](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.hypergeom.html), with a minimality regression check. It yields **3,488 additional rejected documents** under the current remainder frame:

{mdtable(plan_table)}

This is a demanding conditional **zero-decisive-hit** planning design, not evidence that 1% is met or a guaranteed confidence width. A positive finding requires exact hypergeometric inversion at the observed count; a nondecisive source requires retrieval or an unresolved upper bound, not replacement by a zero. Census strata are used where needed. A smaller affordable wave can be specified prospectively, but must report its weaker attainable bounds. Do not stop early after favorable zero counts or replace inaccessible rows with convenient documents.

Retain original π_i and the conditional new π_i=n_new/(N_h−n_old) separately. For the fixed finite frame, a future full total can be formed as the fully adjudicated old-sample subtotal plus a design-weighted estimate for its remainder; this is a conditional two-phase estimator. Do not average old and new weights or reassign the original sample a retrospective probability. If all observations can be treated as one genuinely nonadaptive SRS, that is a separate justified design claim, not a default here. If frame eligibility or strata change, regenerate the plan with exact revised N and retain the previous version.

Some new document records may belong to already seen events. They can inform this document-completeness audit, but those events cannot count as untouched event-level classification test units.

## Additional sample B: independent event/stage classification test

Construct and hash an authoritative cluster frame before algorithm scoring and gold labels, using source case/transaction identifiers and a predeclared broad process/stage grouping protocol. Group all disclosures of the same process, aliases and related stages so no group leaks across development and test. Use the broadest credible shared process/security group for split assignment; evaluate finer information stages within it. Do not silently discard post-label overlap discoveries: pause, reconstruct the frame/inclusion probabilities and redraw before unsealing predictions.

Draw **400 fresh process/event clusters initially, with a minimum of 300**, consistent with the frozen QA scale, stratifying by market, event category, automatic/manual status, ambiguity and year where cell sizes permit. Use a prespecified allocation (at least 100 per market for the initial 400; census small cells and redistribute before drawing). No group from the existing 294 packets, their traced disclosure chains or rule-development materials may enter this untouched test. Within selected clusters, read enough documents to establish earliest qualifying disclosure, separate material stages and focal security. Retain cluster selection probabilities N_h/n_h and document the within-cluster selection or census. The current audit does not pretend that this new cluster frame or its exact π_g already exists.

Weighted document confusion totals use the appropriate document design. Weighted event confusion totals use cluster inclusion probabilities. Pairwise canonicalization reports both SAME and explicitly adjudicated DISTINCT relations plus UNKNOWN, along with cluster-level exact partition recovery and split/merge rates. Resample or otherwise estimate uncertainty at the sampled process/issuer cluster under the actual design; unordered pairs sharing an event are not independent trials. Report market/family cells with insufficient denominator as not estimable.

The initial 400 does not guarantee enough rare positives. For a separate simple independent gold-positive event sample with every event detected, **29 positives** give a one-sided exact 95% lower recall bound above 90%; **42 positives per market** are needed for the analogous four-market Bonferroni claim if every one is detected. With errors, invert the binomial/design-appropriate interval and increase the sample according to a prespecified rule; 29/42 are optimistic all-correct planning cases, not passing evidence. A worst-case simple independent class proportion needs approximately **97 units per relevant class** for a 95% half-width near .10 before design effects. Exact small-count interval construction is described by [NIST](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

The original 400-cluster wave may be enriched prospectively with rare-class strata only if the full stratum counts and selection probabilities are retained. Alternatively, an independently compiled official positive-event census/sample can measure conditional sensitivity within that explicitly bounded frame, after freezing rules; it cannot establish national completeness or be mixed into prevalence-weighted metrics. Never pad positives with later updates of one event. If independent positive counts or frame coverage are inadequate, recall/completeness stays **NOT_IDENTIFIED**, even if all inspected documents agree.

## Acceptance and reporting

Retain frozen targets (overall agreement ≥.90, primary precision ≥.90, false-primary rate ≤.05, each-market agreement ≥.85) as historical targets; their original YAML reviewers were encoded rules, so do not equate those checks to two independent human reviewers. State whether new criteria concern point estimates or prespecified confidence bounds. Withhold a PASS claim where the denominator, source coverage or interval is inadequate. Report source access by market, decisive coverage, unresolved weighted mass, cluster coverage, held-out provenance, rule version and all hard failures. Unresolved ambiguity promoted to primary, use of prices, or systematic category errors remain failures under the frozen policy.

No additional draw is executed in this release. [Sample plan](outputs/INDEPENDENT_REJECTED_SAMPLE_PLAN.csv), [summary](outputs/INDEPENDENT_SAMPLE_PLAN_SUMMARY.json) and `scripts/plan_independent_sample.py` are reproducible planning artifacts, not observations.
''')

    write('H4_RERUN_READINESS.md',fr'''
# Conditional H4 execution readiness

Current status: **NOT_AVAILABLE**. Validation against the actual blank templates returned {h4['dependency_count']} dependency messages and `experiments_executed=false`. No H4 estimates, confidence intervals, cohort or future_runs directory were produced. Messages include repeated row-level missing decisions; they are not {h4['dependency_count']} independent scientific issues.

## Supplied human and author inputs

| Contract | Required content |
|---|---|
| FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv | All 147 identified packets; original identity, Q1–Q6 and both reviewers' notes unchanged; separate final underlying event, role, focal entity, mentioned instruments, equity eligibility, frozen concept, canonical ID, event-bound evidence hashes, clause/topic IDs, real third-party identity, UTC time and rationale. All final fields are currently blank. |
| FINAL_EVENT_REGISTRY_DECISIONS_TEMPLATE.csv | Human assembly/signoff of all 107 original registry records, even those outside the prioritized packet scope; KEEP_CANONICAL, LINK_UPDATE or EXCLUDE, exact canonical identity/concept, equity eligibility, event-bound source hash and approval provenance. Append an admitted sampled population row only if supported by its completed third-party packet adjudication. |
| AUTHOR_INTERPRETATIONS_TEMPLATE.csv | Six author topics: material change; event stage/unit; mentioned versus analyzed instrument; stapled scope; same-session versus underlying identity; legal focal entity. Genuine existing-rule interpretations need rationale and approval evidence. Amendments require a separately versioned protocol. |
| ADJUDICATOR_ATTESTATION_TEMPLATE.json | Genuine independent third-party attestation with YES, named adjudicator, supplier, UTC date and evidence locator. It is intentionally blank. Supplied attestation is recorded, not machine identity authentication. |
| ALLOWED_EVIDENCE_HASHES.csv | Exact original metadata/document paths and hashes bound to event IDs. Hashes from another event cannot be substituted; source bytes are rechecked. Additional manual evidence requires a new versioned intake and manifest. |

The workbook's sheets adjudication, event_decisions and author_interpretations mirror the CSV contracts. Final fields are yellow and blank; original fields are protected against accidental editing. No password or workbook-security authentication is claimed. A third party may explicitly leave UNRESOLVED; the H4 gate will then stay closed. UNSURE is never silently recoded NO.

`ontology_clause_ids` uses the exact IDs in [ONTOLOGY_CLAUSE_INDEX.csv](outputs/ONTOLOGY_CLAUSE_INDEX.csv); `policy_decision_ids` uses author topic IDs; multivalued fields use semicolons. Final concepts are one of the 14 frozen YAML concepts, not the broad historical engine-family names. The adapter maps concepts to historical families only after validation. The final concept dropdown and contract_values sheet supply the exact names.

Metadata can support a final decision only when the frozen unambiguous-evidence rule is genuinely satisfied and the adjudicator explains that basis. A known ambiguity about a document's legal status/materiality cannot be resolved by supplying a metadata hash alone; it must remain unresolved or have the necessary document context acquired. Machine schema checks cannot authenticate the truth of a human rationale. The {len(manual)} missing-original packet dependencies and the conditional earlier-event chains are itemized separately.

## Validation and future commands

From this workspace, using a compatible Python environment with pandas, numpy, openpyxl, pypdf, scipy, requests, beautifulsoup4 and pytest:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -B scripts/rebuild_h4_when_ready.py
# Expected now: exit 2; NOT_AVAILABLE; experiments_executed=false.
```

After genuine decisions are supplied, preserve the completed workbook and export to a **new** intake name. This command exports cells; it does not create, authenticate or validate decisions:

```powershell
python -B scripts/export_completed_workbook.py C:\path\completed.xlsx --intake-name genuine_v1
python -B scripts/rebuild_h4_when_ready.py --adjudications human_intakes/genuine_v1/PACKET_ADJUDICATIONS.csv --registry human_intakes/genuine_v1/EVENT_REGISTRY_DECISIONS.csv --policy human_intakes/genuine_v1/AUTHOR_INTERPRETATIONS.csv --attestation human_intakes/genuine_v1/ADJUDICATOR_ATTESTATION.json
```

Supply the real attestation JSON separately; the exporter does not invent one. Run validation first, inspect the receipt and all evidence, then repeat the same arguments with `--execute` only if the result is READY_FOR_EXECUTION. Do not edit blank release templates into apparent supplied inputs. Unregistered new documents/population identities require an additive intake version and renewed integrity checks. Timestamp fields require UTC offsets. Original labels remain preserved independently of a later final decision.

The protected prior release contains isolated PyArrow builds for Python 3.13 (vendor313) and Python 3.12 (vendor); the future adapter selects the matching directory only after gates pass. Other Python ABIs require a newly verified compatible environment. The actual current environment and package versions are in [ENVIRONMENT_MANIFEST.json](ENVIRONMENT_MANIFEST.json). Parsing/contract validation was executed; the future empirical branch was deliberately not executed because no genuine final inputs exist. This is tested executable preparation, not proof of a future numerical H4 result.

## Future estimator behavior

The adapter uses the preserved historical engine without changing its C1–C6 rules or frozen price/reference parameters. It supplies the explicit human canonical map instead of inferring a new map. It retains exclusions in the audit census; each retained group must have an earlier-or-equal self-canonical record of the same security, a frozen concept and no contradictory aliases. Missing canonical IDs cannot form a cluster. New admitted records must be in the frozen entry window and the reviewed packet population; the unsampled completeness queue is outside this bounded intake until separately reviewed.

After contracts pass, it reconstructs effective sessions, event families, the next-primary timeline, reference search, discontinuity censoring, retained paths, outcomes and KM summaries for H4. Qualifying events without eligible own price paths can still affect boundaries. Rights events remain outcome-ineligible under the historical engine's RIGHTS_TERMS_UNAVAILABLE gate; recovery of terms here is not authorization to change the adjustment method. GULF's missing permitted series also remains a technical exclusion unless a separately authorized price-lineage change occurs.

Historical B0 and B5C are copied as reported comparison conditions from the previous release; they are not rerun or presented as newly adjudicated. H1 remains a human-informed condition with unresolved source and ontology dependencies, not a fully human-validated registry. The old H2 N=1 is a conservative screen outcome, not evidence that only one underlying event qualifies.

Actual execution would create a unique future_runs/H4_UTC directory containing event registry/timeline, event outcomes, cohort Parquet, results, KM and input/code hashes. Historical input checksums and the 1,853-file prior-release manifest must still pass. No existing release is overwritten. Manual amendments, unresolved sources, or new candidates cannot be hidden inside H4.

## Limits of conditional completion

Even a contract-complete H4 would be conditional on the bounded audited registry and source coverage. It would not establish exhaustive exchange disclosure capture, national event completeness, statistical power, causal recovery effects or publication readiness. The revised independent evaluation protocol and missing-source evidence remain separate acceptance requirements.
''')

    acceptance=[
      ('A01','Prior release/input preservation','RESOLVED_TECHNICAL',f"{integ['prior_release']['checked']} prior-manifest files; zero missing/changed; {integ['original_source_inputs_checked']} source inputs match",'No historical release repaired or overwritten'),
      ('A02','Public source bytes', 'RESOLVED_FOR_RECOVERED_DOCUMENTS',f"{recovery['unique_original_PDFs']} PDFs + {recovery['verified_official_issuer_HTML_documents']} verified issuer HTML announcements; {recovery['pending_packet_rows_with_official_document']}/145 pending packets have originals",'Facts can be checked; final event labels remain blank'),
      ('A03','Reviewer read-claim existence','CORROBORATED_WITH_LIMIT',f"{recovery['claims_with_original_bytes_now']}/{recovery['reviewer_read_claims']} packet read claims now have original document bytes",'Does not prove reviewers opened/read them or worked independently'),
      ('A04','Frozen materiality/instrument axes','RESOLVED_RULE_BOUNDARY','Markdown material-change clause and YAML no numeric cutoff; mentioned instrument separated from studied security','Prior blanket conflict claims qualified; no automatic reclassification'),
      ('A05','QC4 blank-ID defect','RESOLVED_TECHNICAL','231/232 old apparent FPs are blank-equality artifacts; 310 missing-ID pairs N/A','Historical pair table cannot be used as clustering accuracy'),
      ('A06','Final event unit, materiality, focal/stapled scope','AUTHOR_DECISIONS_REQUIRED','Six blank author interpretation topics; amendments versioned separately','Final cohort/event boundaries not yet identified'),
      ('A07','Third-party final decisions','THIRD_HUMAN_REQUIRED','147 blank packet decisions; 107 blank registry assembly approvals; three blank pair reviews','H4 NOT_AVAILABLE; H1 not fully human-validated'),
      ('A08','Missing original documents','BLOCKED_SOURCE_ACQUISITION',f"{len(manual)} packet rows: "+'; '.join(f'{m} {n}' for m,n in manual.market.value_counts().items()),'No inaccessible/UNSURE record recoded to NO; event facts and chronology unresolved'),
      ('A09','Earlier underlying-event chronology','CONDITIONAL_MANUAL_DEPENDENCY','Five explicit earlier-letter/order/decision chains in supplemental queue','Earliest canonical timestamp or separate-stage status may change'),
      ('A10','Probability sample and event completeness','INDEPENDENT_EVALUATION_REQUIRED','Original 176 weights preserved; new 3488-document remainder plan and 400-cluster initial QA design','No event-level completeness from disclosure counts or reused development labels'),
      ('A11','H4 machinery','PREPARED_FAIL_CLOSED','Actual blank-input validation executed; future estimator branch unexecuted','No fabricated H4; genuine input/schema pass precedes estimation'),
      ('A12','Historical comparisons and technical gates','RETAINED_WITH_LIMITS','B0/B5C historical only; GULF no series; rights outcomes still gated','Source recovery alone changes no observed outcomes or price adjustments')]
    acc=pd.DataFrame(acceptance,columns=['acceptance_id','issue','status','evidence','downstream_consequence'])
    save(acc,'outputs/FINAL_ACCEPTANCE_MATRIX.csv')
    write('FINAL_DEPENDENCY_AND_ACCEPTANCE_REPORT.md',f'''
# Final dependency and acceptance report

**Technical reconciliation complete with explicit scientific dependencies. H4 is NOT_AVAILABLE.** All eight requested deliverables are present. The manuscript, existing human labels, frozen ontology and historical experiments were not changed or rerun. The one new quantitative computation is sample-size planning; the other executed analyses are source inventory, graph reconstruction and schema/integrity validation.

## Verified findings

- Recovered **{recovery['unique_original_PDFs']} original PDFs and {recovery['verified_official_issuer_HTML_documents']} original issuer HTML announcements** through public official sources. They cover **{recovery['pending_packet_rows_with_official_document']}/145** old pending packets; **{len(manual)}** still lack original documents. The 158-row recovery scope also includes read-claim and traced/source cases beyond the old queue. The 147-row final packet includes the old 145 and two explicitly requested EA stage cases; {len(set(packets.packet_id)&docp)}/147 have source documents.
- The old 145-row pending queue comprises 59 prior source conflicts, 25 other evidence-pending cases and 61 UNSURE records. Both reviewers' original 294-row Q1 counts (4 YES, 229 NO, 61 UNSURE) and their Q1–Q6 decisions/notes are preserved. Identical answers are agreement, not independent evidence of validity.
- Original document existence now corroborates **19/19 packet-level reviewer read claims**. It does not authenticate that reading occurred before labeling, that particular reasoning is correct, or independence. The user attested the two original reviewers were different people working independently; no stronger process evidence has been manufactured.
- The frozen Markdown's material-change requirement prevents treating the absence of a numerical YAML threshold as mandatory inclusion of every fine. Issuer-level credit information is separate from a debenture mentioned. Follow-up rejection is separate from underlying event validity.
- QC4's old 232 apparent FPs include **231 blank-canonical-equality artifacts**. All 310 pairs with either canonical ID missing are not applicable. The 53 nonmissing pairs yield **16/1/2/34** against literal Q5 closure; remaining relations require stage-aware human reference labels.
- The workbook's **147 final packet decisions, 107 registry approvals, six author choices and three pair decisions are blank**. Priorities count distinct saved dependent paths across all conditions, including ablations, without using outcome magnitudes.
- {qa}. The prior release's **1,853 manifest files** and **{integ['original_source_inputs_checked']} original source inputs** passed verification with zero missing/changed files. Both frozen policy files match exactly. The initial priority-dependency test exposed omitted saved ablation dependencies; the implementation was broadened, and the final suite passed without weakening that assertion. The initial failure receipt is retained.

## Acceptance matrix

{mdtable(acc)}

## Precise source-access boundaries

The missing-original queue contains {len(manual)} packet rows ({'; '.join(f'{m}: {n}' for m,n in manual.market.value_counts().items())}). IDX returned one 403 access-control response; 71 further URLs were explicitly not attempted after that host block. The public Bursa iframe also returned 403 in the web tool; no bypass was attempted. A direct MISC portal GET returned 403. KLCC's listed-company document failed DNS/routing and its newer portal failed routing; the Axiata parent document returned HTTP202 without PDF bytes. An attempted GULF issuer HTML locator returned404 and is a failed receipt, not evidence; the original SET rating PDF supplies the relevant source facts.

Hap Seng's public portal exposed ordinary dated announcement-body URLs via public UI resources; these were read as links, never executed as instructions. Eight exact date/entity/transaction-or-person matches and one circular were recovered. Navigation pages, unrelated same-date announcements, UI scripts, annual-report covers and request-error bodies are retained as receipts, not promoted to event evidence. No third-party summaries, search snippets, historical missing-PDF text extractions or bare read-claims were substituted for original bytes.

“Authenticated source evidence” here means captured from a public official issuer/exchange chain, matched by metadata/document identity and sealed by SHA-256. It is not digital-signature certification. The [inventory](DOCUMENT_EVIDENCE_INVENTORY.csv) records the narrower status for every artifact. Scanned original PDFs can exist without usable embedded text: [extraction ledger](evidence/DOCUMENT_TEXT_EXTRACTION.csv) separates those states. The 44 image/unusable-text PDFs require genuine visual review where their contents determine a final judgment; representative requested cases were inspected from actual page images.

The local search covered workspace PDF/Office artifacts and Downloads, plus A32's original-document/attachment/text indexes. A filename-independent content-hash census read all 2,458 enumerated local artifacts (1,097,452,038 bytes); none matched the relevant historical attachment hashes or newly recovered original-document hashes. [Hash census](evidence/LOCAL_DOCUMENT_HASH_CENSUS.csv) and [summary](evidence/LOCAL_HASH_CENSUS_SUMMARY.json) preserve the evidence. Historical A32 attachment references did not establish current original bytes; relevant later 2025/2026 documents lay outside that index's coverage. Search absence is bounded to those locations, not a forensic claim about every disk or reviewer device. The [manual queue](MANUAL_SOURCE_ACQUISITION_QUEUE.csv) supplies exact known URLs, dates, attachment names and titles, with blank acquisition/operator/hash fields. [Conditional event-chain dependencies](MANUAL_EVENT_CHAIN_DEPENDENCIES.csv) separately identify five earlier letters/orders/decisions needed under specified event-unit choices.

The publication-time audit found exact consistency between all 39 HOSE epoch fields and preserved population event timestamps. Thirteen packet date labels differ from the decoded exchange-local date; those labels are not substituted for the event clock. No timestamp or effective-session rule was edited, and API epoch decoding is a consistency check rather than an external certification of the source field's semantics.

## Consequences for empirical claims

No source finding is a newly executed H4 effect. H1's saved N=35 is a human-informed working condition, not fully human validated. H2's N=1 is a conservative screening result, not an estimate of the number of true underlying events. B0 and B5C remain historically reported comparison conditions, copied exactly in [historical comparisons](outputs/HISTORICAL_B0_B5C_RETAINED.csv). GULF is absent from H1 outcomes because no permitted series exists; resolving the bond/issuer axis alone cannot add an outcome. Rights terms recovery also does not change the historical price-adjustment gate.

Final decisions can change family membership, the retained canonical disclosure and every same-security predecessor's next-primary boundary. Future H4 must rebuild reference prices, retained paths, recovery/censoring and KM from the approved registry, not edit saved summaries or add one event in isolation. [H4 readiness](H4_RERUN_READINESS.md) supplies the executable guarded adapter and exact contracts. The current blank-input gate has status NOT_AVAILABLE, dependency_count={h4['dependency_count']}, experiments_executed=false.

Registry completeness is still bounded by original capture, inaccessible documents, event-unit definition, unsampled traced candidates and the excluded population. Original 176 probabilities are preserved, but document-level missed disclosure estimates do not identify distinct missed events. Revised rules using these labels need a fresh event-disjoint test. The [evaluation protocol](REVISED_EVALUATION_PROTOCOL.md) specifies a conditional 3,488-document rejected-remainder plan and a 400-cluster initial independent classification test, with positive-denominator/uncertainty requirements. No new draw or performance claim is fabricated.

## Deliverables and receipts

1. [Ontology consistency audit](ONTOLOGY_CONSISTENCY_AUDIT.md)
2. [Document evidence inventory](DOCUMENT_EVIDENCE_INVENTORY.csv)
3. [Manual-source queue](MANUAL_SOURCE_ACQUISITION_QUEUE.csv)
4. [Prioritized final adjudication workbook](PRIORITIZED_FINAL_ADJUDICATION.xlsx)
5. [Duplicate graph validation](DUPLICATE_GRAPH_VALIDATION.md)
6. [Revised evaluation protocol](REVISED_EVALUATION_PROTOCOL.md)
7. [H4 rerun readiness](H4_RERUN_READINESS.md)
8. This acceptance report and its [machine-readable matrix](outputs/FINAL_ACCEPTANCE_MATRIX.csv).

Receipts: [tests](logs/reconciliation_tests.log), [JUnit](logs/reconciliation_tests.xml), [protected inputs](outputs/PROTECTED_INPUT_INTEGRITY.json), [H4 contract](outputs/H4_CONTRACT_VALIDATION.json), [source acquisition](evidence/ACQUISITION_RESULTS.csv). New release hashes and source versioning are described in [README_REPRODUCE.md](README_REPRODUCE.md). All conclusions are scoped to the captured evidence and tests above; final human/author/source dependencies remain open.
''')

    env={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'packages':{},'openscience':'Not invoked: openscience_research unavailable; bounded direct Codex analysis and planning only','no_unchanged_experiment_reruns':True,'no_new_AI_adjudication_labels':True}
    for package in ['pandas','numpy','scipy','openpyxl','pypdf','requests','beautifulsoup4','pytest']:
        env['packages'][package]=im.version(package)
    write('ENVIRONMENT_MANIFEST.json',json.dumps(env,indent=2))
    write('README_REPRODUCE.md','''
# Source/ontology reconciliation SOURCE-ONTOLOGY-1.0.0

Run from this versioned workspace. All scripts write only here; original sources/releases are read-only inputs. No manuscript, classification-rule or historical experiment changes are made. No third-party decisions are supplied by these scripts.

Existing captured evidence is sufficient for offline reconstruction:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -B scripts/build_evidence.py
python -B scripts/audit_source_timestamps.py
python -B scripts/hash_local_documents.py
python -B scripts/validate_graph.py
python -B scripts/assemble_adjudication.py
python -B scripts/plan_independent_sample.py
python -B scripts/extract_inspection_images.py
python -B scripts/verify_inputs.py
python -B scripts/rebuild_h4_when_ready.py
# The preceding command must currently return 2: expected NOT_AVAILABLE.
python -B -m pytest tests -q -p no:cacheprovider --junitxml=logs/reconciliation_tests.xml
python -B scripts/write_reports.py
python -B scripts/verify_artifacts.py
python -B scripts/seal_release.py
```

For a separate **new audit version** only, prepare_sources.py reconstructs locator queues from preserved metadata/indexes and config/additional_public_sources.csv. acquire_sources.py uses direct public HTTPS GET, verified official domains and no challenge bypass; it resumes exact-URL receipts rather than refetching known URLs. The archived ACQUISITION_MANIFEST.jsonl remains the immutable acquisition history. Original HTML document admissions require exact date/entity markers in config/verified_html_documents.csv; portal pages and failed requests remain receipts. Browsed discovery is documented in evidence/WEB_DISCOVERY_LOG.md.

Do not run assembly over a completed human workbook: it intentionally recreates the blank release template. Export supplied completed workbooks to a unique intake using export_completed_workbook.py; follow H4_RERUN_READINESS.md. A future --execute flag remains gated on genuine final decisions and author evidence. An amendment needs a separately versioned scientific protocol rather than editing the frozen policy.

SHA256SUMS.txt seals all release files except itself and its verification receipt. source_v1.0.0.zip contains scripts/config/tests/contracts for the blank preparation state; source manifests enumerate their exact hashes. The final verification receipt records the count and mismatches without self-reference. Run this reconstruction only in an additive derivative workspace if preserving the published seal.

The new task-specific tests are independent of the historical experiment suite. The initial priority test failure is retained: it exposed omitted ablation-condition dependencies and was corrected in assembly. No test was disabled or weakened. The future empirical H4 estimator branch remains unexecuted; synthetic fixtures test schema rejection only and are never exported as human evidence.
''')
    write('evidence/WEB_DISCOVERY_LOG.md','''
# Ordinary public source discovery

Discovery date: 2 November 2026. Search engine/web retrieval was used to identify primary official sources; exact programmatic captures, UTC timestamps, hashes and status are in ACQUISITION_MANIFEST.jsonl and ACQUISITION_RESULTS.csv.

Official XL joint release, Axiata parent proposed-merger PDF and KLCCP January press release were found through ordinary search. The XL PDF was archived; the parent HTTP202 and KLCCP routing failure were retained without inventing PDF bytes. GULF's original SET attachment was archived; the attempted issuer HTML URL returned404 and is not evidence. HSC/REE/NVL/SHB originals came from official HOSE detail/media APIs; SET PDFs came from actual links on official news pages.

Malaysian follow-up discovery: Hap Seng official /en/bursa-announcements-2024.html, /en/bursa-announcements-2025.html and /en/bursa-announcements.html exposed dated links via public script src assets. Literal .load paths were followed as ordinary display links; no JavaScript was executed and no access controls were bypassed. Same-date nonmatching documents are receipts only. Eight verified body documents and the attached 28 April2026 circular were archived.

MISC official /investor-relations/announcements publicly embeds https://www.insage.com.my/ir/cmn/trps02/Announcements_trps02.aspx?Fullview=Yes&Symbol=3816. That embed is an issuer-delegated locator, not a third-party summary or the original pending announcement. The direct MISC host returned403; no further same-host attempts were made. The public Insage portal only supplied navigation/current records and was not counted as recovered historical evidence.

YTL Power official /investor-relations/company-announcements/ embeds https://www.bursamalaysia.com/market/listed-companies/company-announcements/subscribe/6742/option2/AL%2CALCO. The web tool returned403 for that iframe; no bypass or repeat direct Bursa acquisition was attempted. KLCC's newer official /investor-relations/bursa-announcements/ failed routing. These exact locators are retained for manual source acquisition, without fabricating announcement IDs.

Issuer annual reports, news aggregators and broker/media snippets surfaced in search but were not promoted to contemporaneous original pending-disclosure evidence. Source search snippets alone were not archived as an original document. No conclusions depend on their content as a final human reference.

Method references checked: SciPy hypergeom documentation https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.hypergeom.html and NIST exact small-count interval guidance https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm . These support planning methods, not empirical event labels.
''')
    print(json.dumps({'required_reports_written':5,'acceptance_rows':len(acc),'tests':tests,'source_original_PDFs':recovery['unique_original_PDFs'],'original_HTML_documents':recovery['verified_official_issuer_HTML_documents'],'H4_status':h4['status']}))


if __name__=='__main__':main()
