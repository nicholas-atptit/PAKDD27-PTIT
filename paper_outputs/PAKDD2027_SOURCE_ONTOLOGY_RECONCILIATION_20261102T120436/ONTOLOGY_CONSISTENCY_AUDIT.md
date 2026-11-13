# Frozen ontology and source reconciliation

Status: source facts and rule boundaries audited; final human classification remains pending. No new AI adjudication labels or numerical materiality thresholds were generated.

Both frozen files are controlling evidence: [Markdown](inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md) SHA-256 `2772cfcea46a2ffd570ce98c66b6bc0999de34ba1b80b0a6f53f182f1c89ea8f` and [YAML](inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml) SHA-256 `9cee630106146a563f95b7a4af72cca5d5da930f7bcb4d262dd5e1dcf08b8c2e`. Exact byte matches to the repository originals passed. The separate [human protocol](inputs/HUMAN_ADJUDICATION_PROTOCOL.md) is also preserved.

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

| Clause ID | Location | Application |
|---|---|---|
| MD_MATERIAL_CHANGE | Frozen Markdown paragraph 1 | Contemporaneously documented firm-specific material change; price outcomes forbidden |
| YAML_EXPLICIT_CONCEPT | automatic_high_confidence.qualifying_concepts | One of the 14 listed concepts, with its material/major qualifiers where present |
| YAML_UNAMBIGUOUS_EVIDENCE | automatic_high_confidence.evidence_required | Authoritative title or metadata must be unambiguous; body needed when title is ambiguous |
| YAML_GENERIC_LABEL_INSUFFICIENT | automatic_high_confidence.generic_category_label_is_sufficient | false; category labels alone do not establish facts |
| YAML_ROUTINE_EXCLUSION | routine_or_rejected | Eight routine classes explicitly excluded |
| YAML_AMBIGUITY_FAIL_CLOSED | ambiguity_rule | Context review; unresolved NOT_ASSESSABLE and primary=false |
| MD_PRICE_INDEPENDENCE | Frozen Markdown paragraph 1 and YAML price_outcomes_permitted | No returns, recovery, drawdown or significance in semantic decisions |
| PROTOCOL_REALIZED_ISSUER_EVENT | Human protocol Q1 | Realized issuer-level event; does not define a universal announcement-versus-completion unit |
| PROTOCOL_Q3_FOCAL_ENTITY | Human protocol Q3 | Issuer itself versus subsidiary/insider/third party |
| PROTOCOL_Q4_INSTRUMENT | Human protocol Q4 | Ordinary share question; distinct from a bond/right mentioned in an issuer announcement |
| PROTOCOL_Q5_UNDERLYING_EVENT | Human protocol Q5 | Same underlying event includes notices, offers, results and clarifications |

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

| Packets | Source | Directly observed fact | Remaining judgment |
|---|---|---|---|
| HA-0240;HA-0108 | [5e7f34276432](evidence/documents/5e7f3427643294791efaec9e712b7171b06ecb7cdb71d30d610c1744d8f4d25e.pdf) p2-3 | Decision 397/QD-XPHC dated 7 November 2025 identifies HSC and fines of VND65 million and VND60 million, total VND125 million, for late reporting/disclosure. No supplemental sanction or remedial measure is listed on the inspected page. | Material change under the frozen Markdown policy is an adjudication question. The source proves the sanction and amount, not its research materiality. |
| HA-0114;HA-0014 | [bfeccb2acab5](evidence/documents/bfeccb2acab5a024dc6cf8bfc48c21de20f0f7f10ce07e8dd57bb9a82385e0ae.pdf) p2-3 | Customs Decision 454/QD-XPHC dated 6 November 2025 names REE and sets a VND2,125,200 fine, 20 percent of VND10,626,000 tax underdeclared. The inspected page states tax had already been paid voluntarily. | No quantitative materiality threshold is frozen. Neither automatic admission nor automatic exclusion follows from the amount alone. |
| HA-0006;HA-0016 | [a2ee7b1813be](evidence/documents/a2ee7b1813bed6f6a8e3406d79be54ad9b01fcf4a2b631ea5d22a477805c2f94.pdf) p1-2 | Issuer letter 308/2025-CV-NVLG dated 26 August 2025 reports receipt on 25 August of Court Decision 233/2025/QD-PQTT dated 29 July, dismissing the annulment request concerning award 55/23 HCM. It identifies Nova An Phu as subsidiary and cites a prior issuer disclosure 71/2025-CV-NVLG dated 13 March 2025 about the 11 March award. | The recovered document is the issuer disclosure, not the full court order or prior award. Decide whether finality is a distinct material stage or an update, and retrieve the earlier disclosure if an underlying-dispute event unit is chosen. |
| HA-0086 | [2d277f8aea9c](evidence/documents/2d277f8aea9c6939610638c37e2f01d9276351e2243f487e5d1b77a6e86b6e14.pdf) p1 | GULF letter CS02/2025 dated 1 April 2025 explicitly reports a corporate rating upgrade from A+ to AA- and a senior unsecured debenture rating upgrade from A to AA-. It also documents registration of the newly amalgamated company and cessation of the predecessor legal persons. | The mentioned debenture is not automatically the analyzed security. Existing H1 has no permitted GULF price series and no outcome; any later admission also needs security/price-lineage evidence. |
| HA-0157;HA-0158 | [a545ad86571f](evidence/documents/a545ad86571f790ce0b00619abea3fdc32236c21283c40a5aee50f09bba9957e.pdf) p1 | AIS-CP010/2024 dated 12 July 2024 states that the Supreme Administrative Court dismissed NT's appeal that day, concluding the dispute and removing the claimed additional roaming revenue-share obligation. The claim described is THB16,252 million plus penalty interest; earlier arbitration and court stages are identified. | The occurrence, issuer and legal consequence are source-supported. Initial-dispute versus final-court-stage event unit and the final human ontology decision remain separate. |
| HA-0167 | [3582d18b24cb](evidence/documents/3582d18b24cb114723de3181ca1b2fe8ebef607d76b029561f717f97ba36f767.pdf) p1-2 | SCCC30/2024 dated 23 August 2024 records board approval for SCCC to be joint offeror with Sunrise in LANNA/TAE tender offers, with a combined maximum transaction value of THB5,346.18 million. | A realized board decision and a conditional transaction are distinct facts. Map the governing event stage and family without using outcomes. |
| HA-0181 | [78ccb725ac1c](evidence/documents/78ccb725ac1cfac71111120e4c75487d3813eac0aeaeba5ee81252943b83d8a3.pdf) p1,5-6 | SCCC51/2024 dated 4 October 2024 submits the tender-offer result. The attached result records 16.46 percent acquired and SCCC holdings of 61.44 percent after the offer. | This result disclosure is later than the 23 August board/tender announcement. A follow-up NO does not establish that the underlying acquisition was nonqualifying. |
| HA-0047;HA-0133 | [d324c5277668](evidence/documents/d324c52776689fd401ecb5267cf1fe07072f4bcb6d2e81274932f853d40b785d.pdf) p1 | EA6712/028LT dated 25 December 2024 describes rights-offering subscription materials following the 2 December board proposal. It expressly says the capital increase, rights allocation and EA-W1 warrants remain uncertain and subject to the 7 January 2025 extraordinary meeting approval. | Separate the proposal, implementation disclosure and approved underlying offering. Do not automatically treat 25 December as an initial completed rights event or treat a follow-up NO as absence of an offering. |
| HA-0071 | [fe5e4ff2d9c2](evidence/documents/fe5e4ff2d9c2ae55641436b89295735c4006684e4686990f40d61c1b42c86109.pdf) p1-2 | SHB2382/2026/CV-SHB dated 23 March 2026 specifies ordinary shares, a 6 April record date, 459,370,384 offered shares, VND12,500 issue price and a 100:10 entitlement ratio. | Find the initial decision and distinguish implementation from initial offering. Recovering terms does not by itself authorize a price adjustment or outcome admission. |
| HA-0034 | [5b3e2d393da0](evidence/documents/5b3e2d393da0aee90cb8a812328278d337d8263e2f1f4a1419dd725b206239d2.pdf) p1-2 | The 11 December 2024 joint issuer release says the parties entered a definitive agreement for a proposed merger, with XL as surviving entity. It distinguishes the signed agreement from later completion. | A generic plan title alone was inadequate, but the original issuer document now supplies the agreement context. The formal-announcement versus completion rule still needs recorded human/author interpretation. |
| HA-0129 | [cde2bbc0dcb3](evidence/documents/cde2bbc0dcb358122aeef793148f96d2ad42f679419db39a42214819e7ef585a.pdf) p3 | Court Decision100/2025/QDST-DS dated 8 May 2025 discontinues a bond-sale contract case because the claimant withdrew the claim; the named defendant is Nova Group Corporation rather than the listed issuer's full legal name. | Resolve the exact legal entity and any listed-issuer exposure; do not infer it from the NVL ticker on the covering disclosure. |
| HA-0154 | [1e3c50d1927e](evidence/documents/1e3c50d1927e100a805bfb4df66a7d94898c279310ed07483f51752c433ddfaa.pdf) p1 | VRE71/2025/CV-VCR dated 26 August 2025 describes an internal restructuring merging a wholly owned subsidiary into another Vincom Retail operating subsidiary. | Whether this internal action represents a material issuer-level asset/control change is a human ontology application; it is not settled by the word merger alone. |

For HTML identity checks see [verified_html_documents.csv](config/verified_html_documents.csv); for source paths and acquisition provenance see [inventory](DOCUMENT_EVIDENCE_INVENTORY.csv). A public HTTPS official-origin chain and hash establish the captured bytes and their provenance. No digital-signature authentication, legal certification or proof of reviewer reading is claimed.
