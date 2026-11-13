# Conditional H4 execution readiness

Current status: **NOT_AVAILABLE**. Validation against the actual blank templates returned 306 dependency messages and `experiments_executed=false`. No H4 estimates, confidence intervals, cohort or future_runs directory were produced. Messages include repeated row-level missing decisions; they are not 306 independent scientific issues.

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

Metadata can support a final decision only when the frozen unambiguous-evidence rule is genuinely satisfied and the adjudicator explains that basis. A known ambiguity about a document's legal status/materiality cannot be resolved by supplying a metadata hash alone; it must remain unresolved or have the necessary document context acquired. Machine schema checks cannot authenticate the truth of a human rationale. The 66 missing-original packet dependencies and the conditional earlier-event chains are itemized separately.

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
