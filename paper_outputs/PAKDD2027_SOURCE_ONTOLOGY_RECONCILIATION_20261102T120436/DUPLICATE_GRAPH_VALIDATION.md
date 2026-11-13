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
