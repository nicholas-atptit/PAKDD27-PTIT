"""Execute the additive human-label revalidation. No manuscript or historical writes.

All current decisions depend on labels, source attributes and frozen policy;
no event identifiers, tickers or measured outcomes select an inclusion rule.
"""
from __future__ import annotations

import contextlib
import importlib.util
import json
import platform
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from human_core import *  # noqa: F403

sys.path.insert(0, str(ROOT / ("vendor313" if sys.version_info[:2] == (3, 13) else "vendor")))
sys.path.insert(0, str(ROOT / "historical_source"))
from vdq import estimands as es, io, lexicon as lx, pipeline as pl, price_qc, registry_qc as rq


def log(s):
    print(s, flush=True)
    with open(ROOT / "logs/run.log", "a", encoding="utf-8") as f:
        f.write(str(s) + "\n")


def historical_integrity():
    rows = []
    for base in [HIST, CLOSE, io.REL]:
        for line in (base / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            expected, name = line.split(maxsplit=1)
            path = base / name.lstrip("*").removeprefix("./")
            actual = sha(path) if path.exists() else "MISSING"
            rows.append({"manifest": str(base / "SHA256SUMS.txt"), "path": str(path), "expected": expected,
                         "observed": actual, "matches": expected == actual})
    save(pd.DataFrame(rows), "evidence/HISTORICAL_MANIFEST_VERIFICATION.csv")
    # Snapshot current bytes independently from historical (possibly stale) receipts.
    paths = sorted({p for b in [HIST, io.REL] for p in b.rglob("*") if p.is_file()})
    lock = pd.DataFrame([{"path": str(p), "sha256": sha(p), "bytes": p.stat().st_size} for p in paths])
    save(lock, "evidence/HISTORICAL_CURRENT_STATE_LOCK.csv")
    log(f"Historical manifests: {len(rows)} entries; {sum(not r['matches'] for r in rows)} pre-existing mismatches")
    return lock


def load_key_after_validation(d):
    key = read(CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv")
    assert key.packet_id.is_unique and set(key.packet_id) == set(d.packet_id)
    extra = [c for c in key if c not in d or c == "packet_id"]
    z = d.merge(key[extra], on="packet_id", validate="one_to_one")
    sample = read(HIST / "evidence/HELDOUT_SAMPLE_KEY.csv")
    lookup = sample.set_index("eval_id").event_id_v9
    z["event_id"] = [lookup[r.record_id] if r.set == "HELDOUT_176" else r.record_id for r in z.itertuples()]
    z["human_consensus"] = np.where(z[q(1)] == z[q(1, 2)], z[q(1)], "PENDING_ADJUDICATION")
    # Do not synthesize final adjudication from consensus.
    assert z.adjudicator_final_label.eq("").all() and z.adjudicator_notes.eq("").all()
    return z, sample


def audit_sources(z, sample):
    spec = importlib.util.spec_from_file_location("historical_evidence_reader", CLOSE / "scripts/build_evidence_index.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    raw = m.load_raw()
    bysec = {k: g for k, g in raw.groupby("security_id")}
    pop = io.population().set_index("event_id_v9")
    frozen = io.frozen()["frozen_primary_registry"].set_index("event_id")
    sidmap = {**pop.security_id.to_dict(), **frozen.security_id.to_dict()}
    evid = []
    for r in z.to_dict("records"):
        sid = sidmap[r["event_id"]]
        event_timestamp = frozen.loc[r["event_id"], "event_timestamp"] if r["event_id"] in frozen.index else pop.loc[r["event_id"], "event_timestamp"]
        hit = m.match(bysec, sid, r["official_title_verbatim"], r["date"])
        evid.append({"packet_id": r["packet_id"], "event_id": r["event_id"], "security_id": sid,
                     "source_event_timestamp": event_timestamp,
                     "local_official_record_found": hit is not None,
                     "source_evidence_level": "OFFICIAL_METADATA_TITLE_SUMMARY_ONLY" if hit is not None else "SEALED_TITLE_ONLY_NO_OFFICIAL_RAW",
                     "local_source_file": hit.file if hit is not None else "",
                     "source_title": hit.title if hit is not None else "", "source_summary": hit.summary if hit is not None else "",
                     "source_attachments_metadata": hit.attachments if hit is not None else "",
                     "source_url": hit.url if hit is not None else "", "underlying_document_opened_in_this_run": False,
                     "reviewer_notes_claim_document_read": bool(re.search(r"Đã đọc", r[q(6)])),
                     "document_claim_status": "USER_SUPPLIED_REVIEWER_NOTE_NOT_INDEPENDENTLY_VERIFIED" if re.search(r"Đã đọc", r[q(6)]) else "NO_DOCUMENT_REVIEW_ASSERTED"})
    ev = pd.DataFrame(evid)
    save(ev, "evidence/LOCAL_SOURCE_RETRIEVAL_AUDIT.csv")
    source_files = {REPO / p for p in ev.local_source_file if p}
    source_files |= set(io.INPUTS.values())
    source_files |= {HIST / "evidence/HELDOUT_STRATA.csv", HIST / "evidence/HELDOUT_SAMPLE_KEY.csv",
                     CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_PACKET_BLINDED.xlsx",
                     CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv"}
    save(pd.DataFrame([{"path": str(p), "sha256": sha(p), "bytes": p.stat().st_size} for p in sorted(source_files)]), "evidence/INPUT_SOURCE_HASHES.csv")
    z = z.merge(ev, on=["packet_id", "event_id"], validate="one_to_one")
    z["human_group"] = z.packet_id.map(normalized_groups(z))
    # Structural graph validity does not certify that the named underlying events coincide.
    edges = []
    zi = z.set_index("packet_id")
    for r in z.to_dict("records"):
        for j in sorted(links(r[q(5)])):
            t = zi.loc[j]
            a, b = r["official_title_verbatim"], t.official_title_verbatim
            ta, tb = lx.tokens(a), lx.tokens(b)
            same_record = r["event_id"] == t.event_id
            same_title = lx.normalize_headline(a) == lx.normalize_headline(b)
            shared_key = bool(lx.entity_keys(a) & lx.entity_keys(b))
            text_overlap = len(ta & tb) / len(ta | tb) if ta | tb else 0.
            # Mere token overlap is diagnostic only; it cannot close an event-identity judgment.
            supported = same_record or (r["local_official_record_found"] and t.local_official_record_found and (same_title or shared_key))
            edges.append({"packet_id": r["packet_id"], "target_packet_id": j, "same_population_record": same_record,
                          "same_title": same_title, "shared_named_key": shared_key, "jaccard": text_overlap,
                          "source_supported_link": supported, "status": "SOURCE_METADATA_SUPPORTED" if supported else "REQUIRES_EVENT_IDENTITY_ADJUDICATION"})
    edge = pd.DataFrame(edges)
    save(edge, "evidence/HUMAN_DUPLICATE_LINK_AUDIT.csv")
    return z, edge


def evidence_screen(z, edges):
    # Frozen ontology does not specify a minimum penalty amount or a negative-event direction.
    # These checks flag conflicts; they do not reverse a reviewer label.
    statuses, support_labels, reasons, support_types = [], [], [], []
    zi = z.set_index("packet_id")
    parent = {i: i for i in z.event_id.unique()}
    order = z.drop_duplicates("event_id").set_index("event_id").source_event_timestamp.map(lambda x: pd.Timestamp(x).value).to_dict()
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for edge in edges[edges.source_supported_link].itertuples():
        a, b = find(zi.loc[edge.packet_id, "event_id"]), find(zi.loc[edge.target_packet_id, "event_id"])
        first, last = sorted([a, b], key=lambda e: (order[e], e))
        parent[last] = first
    z["source_supported_human_canonical_id"] = z.event_id.map(lambda e: find(e))
    z["packet_alias_of_same_population_record"] = z.event_id.duplicated(keep=False)
    gcanon = {}
    for gid, g in z.groupby("human_group"):
        gcanon[gid] = g.sort_values(["date", "packet_id"]).iloc[0].packet_id
    for r in z.to_dict("records"):
        label, title, note = r["human_consensus"], r["official_title_verbatim"], r[q(6)]
        txt = lx.nfc(title + " " + r["source_summary"])
        raw = r["local_official_record_found"]
        concepts = set(lx.concepts(txt)) & set(FAMILIES)
        ln = edges[(edges.packet_id == r["packet_id"]) & edges.source_supported_link] if len(edges) else edges
        earlier = [j for j in ln.target_packet_id
                   if zi.loc[j, "event_id"] != r["event_id"] and
                   pd.Timestamp(zi.loc[j, "source_event_timestamp"]) <= pd.Timestamp(r["source_event_timestamp"])] if len(ln) else []
        update = bool(earlier) and bool(re.search(r"result|clarif|amend|update|progress|báo cáo kết quả|công văn|ngày ĐKCC|registration|deadline", title, re.I))
        # Human Q3/Q4 + objective title attributes, independent of AI reference labels.
        insider = bool(re.search(r"người nội bộ|người có liên quan|tổ chức có liên quan|NNB\b|TCCLQ|NLQ|TCLQ|người CLQ|Sub\. S-hldr|Interest.*Securities|Director.*Interest", title, re.I))
        instrument = bool(re.search(r"\b[A-Z0-9]+-W\d+\b", title)) and bool(re.search(r"suspension|termination|last trading|expir", title, re.I))
        subsidiary = r[q(3)] == "NO" and bool(re.search(r"giảm vốn.*tại Công ty|Capital Reduction of PT", title, re.I))
        routine = bool(re.search(r"các khoản.*vay|borrowings|Bondholders.*Meeting|Holders General Meeting|Funds for Payment|dividend|Annual Report|Financial Statement|Periodic Report|AGM|EGM|Secretary|Change.*Director", title, re.I))
        why, stype = [], ""
        supported = label
        if label == "UNSURE":
            status, supported = "HUMAN_UNSURE", "UNSURE"
            why = ["BOTH_REVIEWERS_UNSURE_NO_ADJUDICATION"]
        elif label not in {"YES", "NO"}:
            status, supported = "PENDING_ADJUDICATION", "UNRESOLVED"
            why = ["REVIEWER_DISAGREEMENT"]
        elif label == "YES":
            if not raw:
                why.append("NO_LOCAL_OFFICIAL_RECORD")
            if r[q(3)] != "YES" or r[q(4)] != "YES":
                why.append("FOCAL_ENTITY_OR_ORDINARY_SHARE_UNRESOLVED_OR_NEGATIVE")
            if re.search(r"^Plan of Merger and Acquisition$|proposed|plan to", title, re.I):
                why.append("REALIZATION_NOT_ESTABLISHED_BY_TITLE")
            if not concepts or r[q(2)] == "NONE_ROUTINE_OR_NOT_QUALIFYING":
                why.append("NO_UNAMBIGUOUS_REALIZED_CONCEPT_IN_LOCAL_EVIDENCE")
            if why:
                status = "PENDING_ADJUDICATION" if why == ["NO_LOCAL_OFFICIAL_RECORD"] else "HUMAN_SOURCE_CONFLICT"
                supported = "UNRESOLVED"
            else:
                status, stype = "HUMAN_CONFIRMED_VALID", "OFFICIAL_UNAMBIGUOUS_TITLE_WITH_HUMAN_CONSENSUS"
        else:
            if insider or instrument or subsidiary:
                stype = "FOCAL_OR_INSTRUMENT" if not insider else "INSIDER_TRANSACTION"
            elif update:
                stype = "SUPPORTED_DUPLICATE_UPDATE"
            elif re.search(r"xử phạt|sanction|penalty", txt, re.I):
                why.append("FROZEN_POLICY_HAS_NO_PENALTY_MATERIALITY_THRESHOLD")
            elif re.search(r"capital reduction|giảm vốn|sáp nhập|rating.*affirm|affirmation|court.*ruling|Supreme Court Ruling", title, re.I):
                why.append("TITLE_NAMES_FROZEN_ONTOLOGY_CONCEPT_OR_UNRESOLVED_ACTION_SCOPE")
            elif concepts and not routine:
                why.append("NEGATIVE_LABEL_NEEDS_ONTOLOGY_OR_EVENT_ROLE_ADJUDICATION")
            else:
                stype = "TITLE_ROUTINE_OR_NONQUALIFYING_HUMAN_CONSENSUS"
            if not raw:
                why.append("NO_LOCAL_OFFICIAL_RECORD")
            if why:
                status = "PENDING_ADJUDICATION" if why == ["NO_LOCAL_OFFICIAL_RECORD"] else "HUMAN_SOURCE_CONFLICT"
                supported = "UNRESOLVED"
            else:
                status = "HUMAN_CONFIRMED_DUPLICATE_OR_UPDATE" if update and not (insider or instrument or subsidiary) else "HUMAN_CONFIRMED_INVALID"
        statuses.append(status)
        support_labels.append(supported)
        reasons.append(";".join(why))
        support_types.append(stype)
    z["human_evidence_status"], z["supported_label"] = statuses, support_labels
    z["adjudication_reason"], z["support_type"] = reasons, support_types
    z["adjudication_required"] = ~z.supported_label.isin(["YES", "NO"])
    z["final_permitted_research_action"] = np.select(
        [z.supported_label.eq("YES"), z.supported_label.eq("NO"), z.human_consensus.eq("UNSURE")],
        ["APPLY_SUPPORTED_DECISIVE_LABEL", "EXCLUDE_AS_INDEPENDENT_PRIMARY_DISCLOSURE_WITH_ROLE_RECORDED", "PRESERVE_UNSURE_CONDITIONAL_SENSITIVITY_ONLY"],
        default="EVIDENCE_BASED_ADJUDICATION_REQUIRED_CONDITIONAL_SENSITIVITY_ONLY")
    # A consensus decision is recorded even where its use as a final research truth is not allowed.
    save(z[["packet_id", "set", "record_id", "event_id", "market", "ticker", "date", q(1), q(1, 2), q(2), q(2, 2),
            "human_consensus", "supported_label", "human_evidence_status", "adjudication_required", "adjudication_reason",
            "support_type", "human_group", "final_permitted_research_action", "adjudicator_final_label", "adjudicator_notes", q(6), q(6, 2)]], "HUMAN_CONSENSUS_LABELS.csv")
    histreg = read(CLOSE / "outputs/CORRECTED_EVENT_REGISTRY.csv")
    cmap = histreg.set_index("original_event_id").corrected_canonical_id
    z["existing_canonical_event_group"] = z.event_id.map(cmap).fillna("")
    z["human_ontology_family"] = z[q(2)]
    save(z, "HUMAN_AI_LABEL_COMPARISON.csv")
    queue = z[z.adjudication_required].copy()
    queue["queue_priority"] = np.where(queue.set.eq("REGISTRY_107"), "P1_EXISTING_COHORT_OR_TIMELINE", "P2_COMPLETENESS_OR_POSSIBLE_NEW_PATH")
    save(queue.sort_values(["queue_priority", "market", "ticker", "date"]), "HUMAN_ADJUDICATION_REQUIRED.csv")
    save(z[["packet_id", "set", "event_id", "market", "ticker", "date", "human_group", q(5),
            "human_evidence_status", "support_type", "existing_canonical_event_group", "source_supported_human_canonical_id",
            "packet_alias_of_same_population_record"]], "HUMAN_CANONICAL_EVENT_RECONCILIATION.csv")
    return z


def detection(z):
    metrics, matrices = [], []
    held = read(CLOSE / "outputs/DISCLOSURE_CLASSIFICATION_EVALUATION.csv").set_index("eval_id")
    reg = read(CLOSE / "outputs/EVENT_ADJUDICATION_LEDGER.csv").set_index("event_id")
    for popname in ["REGISTRY_107", "HELDOUT_176"]:
        d = z[z.set == popname].copy()
        if popname == "REGISTRY_107":
            pred = d.event_id.map(reg.rule_semantic_status).isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
            tests = {"QC2_QC3_INVALIDITY_POSITIVE": (pred, "INVALID")}
            # Q3 and Q4 are distinct human targets, not substituted for Q1.
            focal = d.event_id.map(reg.rule_reasons).str.contains("SUBJECT_IS_INSIDER", regex=False)
            inst = d.event_id.map(reg.instrument).ne("SHARE")
            tests.update({"QC2_FOCAL_ISSUER_ERROR_POSITIVE": (focal, "Q3"), "QC2_NONSHARE_INSTRUMENT_POSITIVE": (inst, "Q4")})
        else:
            concept = d.record_id.map(held.det_any_concept).eq("True") & d.record_id.map(held.det_routine_type).eq("")
            tests = {"QC3_MISSED_PRIMARY_CONCEPT_SCREEN": (concept, "VALID"),
                     "ORIGINAL_ACCEPTANCE_VALIDITY_POSITIVE": (pd.Series(False, index=d.index), "VALID")}
        for gate, (pred, target) in tests.items():
            refs = ["REVIEWER_DECISIVE_LITERAL", "EVIDENCE_SCREENED_DECISIVE"] if target in {"INVALID", "VALID"} else ["REVIEWER_DECISIVE_LITERAL"]
            for reference in refs:
                base_truth = d.human_consensus if reference == "REVIEWER_DECISIVE_LITERAL" else d.supported_label
                if target == "INVALID":
                    truth = base_truth.map({"YES": "NO", "NO": "YES"}).fillna("UNSURE")
                elif target.startswith("Q"):
                    truth = d[q(int(target[-1]))].map({"YES": "NO", "NO": "YES"}).fillna("UNSURE")
                else:
                    truth = base_truth
                for market in ["ALL", *sorted(d.market.unique())]:
                    mask = d.market.eq(market) if market != "ALL" else pd.Series(True, index=d.index)
                    a, b = binary_metrics(pred[mask], truth[mask], popname + ":" + market, gate, reference,
                                          ~d.loc[mask, "local_official_record_found"])
                    metrics.append(a)
                    matrices.append(b)
    # Q5 pair comparisons are descriptive: pairs sharing records are dependent.
    d = z[z.set.eq("REGISTRY_107")].copy()
    old = read(CLOSE / "outputs/CORRECTED_EVENT_REGISTRY.csv").set_index("original_event_id").corrected_canonical_id
    predictions, truths, pairs = [], [], []
    for _, g in d.groupby("security_id"):
        rows = list(g.itertuples())
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                pred = old[a.event_id] == old[b.event_id]
                truth = a.human_group == b.human_group
                predictions.append(pred)
                truths.append("YES" if truth else "NO")
                pairs.append({"event_id_a": a.event_id, "event_id_b": b.event_id,
                              "qc_same_group": pred, "reviewer_same_group": truth,
                              "reference_status": "HUMAN_Q5_GRAPH_NOT_FINAL_EVENT_ADJUDICATION"})
    a, b = binary_metrics(predictions, truths, "REGISTRY_SAME_SECURITY_PAIRS:ALL", "QC4_DUPLICATE_GROUP", "REVIEWER_Q5_GRAPH_LITERAL")
    a["ci95_lo"], a["ci95_hi"], a["ci_method"] = np.nan, np.nan, "NOT_ESTIMATED_DEPENDENT_PAIRS"
    metrics.append(a)
    matrices.append(b)
    save(pd.DataFrame(pairs), "evidence/CANONICAL_PAIR_COMPARISON.csv")
    save(pd.concat(metrics, ignore_index=True), "HUMAN_REFERENCED_QC_METRICS.csv")
    save(pd.DataFrame(matrices), "QC_CONFUSION_MATRICES.csv")
    coverage = z.groupby(["set", "market", "human_consensus", "source_evidence_level", "supported_label"]).size().rename("n").reset_index()
    save(coverage, "evidence/SOURCE_AND_LABEL_COVERAGE.csv")
    # Independent source price ledgers are retained, never relabeled as human semantic evidence.
    for name in ["PRICE_FLAG_RUN_EVIDENCE.csv", "PRICE_SUSPENSION_DISCLOSURE_CHECK.csv", "QC_DETECTION_EFFECTIVENESS_FINAL.csv"]:
        data = read(CLOSE / "outputs" / name)
        save(data, "evidence/HISTORICAL_" + name)
    rows = []
    for gate, status, meaning in [
        ("SOURCE_COMPLETENESS", "PASS_WITH_LIMITATIONS", "Local official metadata re-opened; attached underlying documents not supplied/opened; Bursa source missing"),
        ("INSTRUMENT_IDENTIFICATION", "PASS_WITH_LIMITATIONS", "Q4 human comparisons available in registry census; instrument is not event semantics"),
        ("EVENT_SEMANTICS", "PASS_WITH_LIMITATIONS", "Literal independent user-attested reviewer reference available; evidence conflicts and UNSURE prevent full accuracy claims"),
        ("FOCAL_ISSUER", "PASS_WITH_LIMITATIONS", "Q3 comparison available; issuer and subsidiary ambiguity retained"),
        ("CANONICALIZATION", "PASS_WITH_LIMITATIONS", "Q5 graph structurally valid; only same-record/same-title/named-key links applied definitively"),
        ("SESSION_TIMING", "PASS_WITH_LIMITATIONS", "Frozen exchange cutoffs and date-only convention rerun; baseline equality checked, not independently retimestamped"),
        ("CORPORATE_ACTIONS", "PASS_WITH_LIMITATIONS", "Unresolved rights terms excluded; no fabricated adjustment factors"),
        ("STALE_PRICES_SUSPENSIONS", "PASS_WITH_LIMITATIONS", "Price flags reclassified; historical independent validation: confirmed and unverified runs remain distinct"),
        ("REFERENCE_PRICE", "PASS_WITH_LIMITATIONS", "Validity and staleness ceilings enforced; reference gate interacts with price clock"),
        ("CENSORING_BOUNDARIES", "PASS_WITH_LIMITATIONS", "Every condition reconstructs active next-primary timeline; unresolved memberships define alternatives"),
        ("OUTCOME_ELIGIBILITY", "PASS_WITH_LIMITATIONS", "Price paths and outcomes regenerated; conservative cohort small; conditional cohorts not validated")]:
        rows.append({"gate": gate, "verdict": status, "basis": meaning, "independent_full_population_accuracy": "NOT_VERIFIABLE"})
    save(pd.DataFrame(rows), "QC_GATE_EFFECTIVENESS_HUMAN.csv")


def completeness(z, sample):
    ho = z[z.set == "HELDOUT_176"].merge(sample[["eval_id", "stratum"]], left_on="record_id", right_on="eval_id", validate="one_to_one")
    strata = pd.read_csv(HIST / "evidence/HELDOUT_STRATA.csv")
    a, b = ht_estimates(ho, strata)
    save(a, "HUMAN_WEIGHTED_FALSE_EXCLUSION_ESTIMATES.csv")
    save(b, "evidence/HUMAN_FALSE_EXCLUSION_STRATA_DETAIL.csv")
    ho = ho.merge(strata, on=["market", "stratum"], validate="many_to_one")
    ho["inclusion_probability"] = ho.sample_n / ho.population_n
    ho["sampling_weight"] = 1 / ho.inclusion_probability
    ho["qualifying_rejected_disclosure_status"] = ho.supported_label
    ho["distinct_omitted_event_population_total"] = "NOT_ESTIMABLE_EVENT_CLUSTER_INCLUSION_PROBABILITIES_UNKNOWN"
    ho["omitted_initial_disclosure_status"] = "NOT_ADJUDICATED"
    save(ho, "HUMAN_FALSE_NEGATIVE_LEDGER.csv")
    save(z[z.set.eq("FN_TRACED_FIRST_DISCLOSURE")], "evidence/ADDITIONAL_P1_FIRST_DISCLOSURES.csv")
    q0 = read(CLOSE / "outputs/UNRESOLVED_ADJUDICATION_QUEUE.csv")
    unsampled = q0[q0.set.eq("UNSAMPLED_CANDIDATE_DISCOVERED_DURING_FN_TRACING")].copy()
    unsampled["current_human_label"] = "NOT_PROVIDED"
    unsampled["probability_sample_eligible"] = False
    save(unsampled, "evidence/UNSAMPLED_66_UNLABELED_CANDIDATES.csv")
    return a, b, ho


def event_rows(z, ctx):
    # One population record per event_id. Packet aliases must never duplicate events.
    zi = z.sort_values("packet_id").drop_duplicates("event_id").set_index("event_id")
    e = ctx.events.copy()
    for c in ["human_consensus", "supported_label", "human_evidence_status", "adjudication_reason", "support_type", "packet_id", "human_group"]:
        e[c] = e.event_id.map(zi[c])
    return e, zi


def human_context(z, ctx, mode, add_candidates=False):
    e, zi = event_rows(z, ctx)
    e["original_ai_semantic_status"] = e.semantic_status
    # H1 begins from source-attribute-only corrections, not B5's AI family/process decisions.
    tiers = read(CLOSE / "outputs/SOURCE_EVIDENCE_INDEX.csv").set_index("record_id").evidence_tier
    t1_bad = e.semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"]) & e.event_id.map(tiers).eq("T1_OBJECTIVE_SOURCE_ATTRIBUTE")
    e["semantic_status"] = "UNCORRECTED_UNRESOLVED_BASELINE"
    e.loc[t1_bad, "semantic_status"] = "CONFIRMED_INVALID"
    e["corrected_family"] = e.family
    e.loc[e.supported_label.eq("NO"), "semantic_status"] = "CONFIRMED_INVALID"
    e.loc[e.supported_label.eq("YES"), "semantic_status"] = "HUMAN_SUPPORTED_VALID"
    for idx in e.index[e.supported_label.eq("YES")]:
        concept = zi.loc[e.at[idx, "event_id"], q(2)]
        e.at[idx, "corrected_family"] = rq.CONCEPT_TO_FAMILY.get(concept, concept)
    if mode == "H2":
        e.loc[~e.supported_label.isin(["YES", "NO"]), "semantic_status"] = "INSUFFICIENT_EVIDENCE"
    elif mode == "H3_LITERAL":
        e["semantic_status"] = np.where(e.human_consensus.eq("YES"), "CONDITIONAL_REVIEWER_LITERAL_YES", "CONFIRMED_INVALID")
    elif mode in {"H3_ALL_POSSIBLE", "H3_BOUNDARIES"}:
        # Unknown stays unknown in evidence columns; this is an explicit hypothetical membership.
        unknown = ~e.supported_label.isin(["YES", "NO"])
        e.loc[unknown, "semantic_status"] = "CONDITIONAL_UNRESOLVED_INCLUDED"
        if mode == "H3_BOUNDARIES":
            e.loc[unknown, "frozen_technical_main"] = False
    if add_candidates:
        pop = io.population().set_index("event_id_v9")
        used = set(e.event_id)
        new = zi[~zi.index.isin(used)]
        if mode == "H3_LITERAL":
            new = new[new.human_consensus.eq("YES")]
        else:
            new = new[new.supported_label.ne("NO") & (new[q(2)].ne("NONE_ROUTINE_OR_NOT_QUALIFYING") | new.set.eq("FN_TRACED_FIRST_DISCLOSURE"))]
        adds = []
        for eid, r in new.iterrows():
            p = pop.loc[eid]
            concept = r[q(2)]
            # Historical omitted-event families are permitted only as explicitly
            # conditional hypotheses when reviewers supplied NONE or UNSURE.
            fam = r.ai_family if concept == "NONE_ROUTINE_OR_NOT_QUALIFYING" else rq.CONCEPT_TO_FAMILY.get(concept, concept)
            eff = pl.effective_session(p.market, p.event_timestamp, p.timestamp_precision, ctx.calendars[p.market], ctx.params["timing_cutoffs_local"])
            a = {c: "" for c in ctx.events}
            a.update({"event_id": eid, "security_id": p.security_id, "ticker": p.ticker, "market": p.market,
                      "issuer_name": p.issuer_name, "event_date": p.event_date, "event_timestamp": p.event_timestamp,
                      "timestamp_precision": p.timestamp_precision, "headline": p.headline_or_description, "source": p.source,
                      "family": fam, "corrected_family": fam, "effective_session": eff,
                      "frozen_technical_main": p.security_id in set(ctx.prices.security_id), "frozen_rights_event": fam == "RIGHTS_OFFERING",
                      "frozen_strict_technical": False, "frozen_strict_outcome": False,
                      "semantic_status": "CONDITIONAL_UNRESOLVED_NEW_EVENT", "instrument": "SHARE", "subject": "UNRESOLVED",
                      "concepts": concept, "human_consensus": r.human_consensus, "supported_label": r.supported_label,
                      "human_evidence_status": r.human_evidence_status, "adjudication_reason": r.adjudication_reason,
                      "support_type": r.support_type, "packet_id": r.packet_id, "human_group": r.human_group})
            adds.append(a)
        if adds:
            e = pd.concat([e, pd.DataFrame(adds)], ignore_index=True)
    return pl.Context(e, ctx.prices, ctx.calendars, ctx.session_pos, dict(ctx.params, canonical_rules=["C1", "C3"]))


@contextlib.contextmanager
def linked_canonicalization(z, edges, conditional=False):
    original = rq.canonicalize
    zi = z.set_index("packet_id")
    use = edges if conditional else edges[edges.source_supported_link]
    pairs = [(zi.loc[r.packet_id, "event_id"], zi.loc[r.target_packet_id, "event_id"]) for r in use.itertuples()]

    def canonical(ev, pos, params):
        if ev.empty:
            return original(ev, pos, params)
        out = original(ev, pos, params)
        parent = dict(zip(out.event_id, out.canonical_event_id))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        order = {r.event_id: (r.effective_session, r.event_timestamp, r.event_id) for r in out.itertuples()}
        for a, b in pairs:
            if a in parent and b in parent:
                aa, bb = find(a), find(b)
                first, last = sorted([aa, bb], key=lambda i: order[i])
                parent[last] = first
        out["canonical_event_id"] = [find(i) for i in out.event_id]
        out["duplicate_group"] = "G-" + out.canonical_event_id
        out["group_role"] = np.where(out.event_id.eq(out.canonical_event_id), "CANONICAL", "DUPLICATE_OR_UPDATE")
        out.loc[out.group_role.eq("DUPLICATE_OR_UPDATE") & out.canonicalization_rule.eq(""), "canonicalization_rule"] = "HUMAN_Q5_CONDITIONAL_LINK" if conditional else "HUMAN_Q5_SOURCE_SUPPORTED_LINK"
        return out
    rq.canonicalize = canonical
    try:
        yield
    finally:
        rq.canonicalize = original


def run_all(z, edges):
    params = json.loads((ROOT / "historical_source/config/qc_params_v1_1.json").read_text(encoding="utf-8"))
    prices = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
    prices.to_parquet(ROOT / "outputs/RECOMPUTED_PRICE_PANEL_WITH_VALIDITY.parquet", index=False)
    ctx = pl.build_context(params, prices)
    full = pl.CONDITIONS["B5_INTEGRATED_CORRECTED"]
    runs = {name: pl.run(ctx, gates) for name, gates in {**pl.CONDITIONS, **pl.ABLATIONS}.items()}
    evidx = read(CLOSE / "outputs/SOURCE_EVIDENCE_INDEX.csv").set_index("record_id")
    evc = ctx.events.copy()
    revert = evc.semantic_status.eq("WRONG_EVENT_FAMILY") | (evc.semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"]) & ~evc.event_id.map(evidx.evidence_tier).eq("T1_OBJECTIVE_SOURCE_ATTRIBUTE"))
    evc.loc[revert, "corrected_family"] = evc.loc[revert, "family"]
    evc.loc[revert, "semantic_status"] = "CONFIRMED_VALID_UNCORRECTED_IN_B5C"
    ctxc = pl.Context(evc, prices, ctx.calendars, ctx.session_pos, dict(params, canonical_rules=["C1", "C3"]))
    runs["B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY"] = pl.run(ctxc, full)
    # Frozen B6 additions are historical inputs, never relabeled as human-confirmed additions.
    adds = pd.read_csv(CLOSE / "outputs/B6_ADDED_EVENTS.csv", keep_default_na=False)
    adds = adds[adds.semantic_status.str.startswith("ADDED_FALSE_NEGATIVE_QUALIFYING")].copy()
    adds.effective_session = pd.to_datetime(adds.effective_session)
    for c in ["frozen_technical_main", "frozen_rights_event", "frozen_strict_technical", "frozen_strict_outcome"]:
        adds[c] = adds[c].map(io.truthy)
    ctx6 = pl.Context(pd.concat([ctx.events, adds], ignore_index=True), prices, ctx.calendars, ctx.session_pos, params)
    runs["B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"] = pl.run(ctx6, full)
    human_names = {"H1_HUMAN_DECISIVE_CORRECTIONS": ("H1", False), "H2_HUMAN_CONSERVATIVE": ("H2", False),
                   "H3_HUMAN_UNCERTAINTY_SENSITIVITY_ALL_POSSIBLE": ("H3_ALL_POSSIBLE", True),
                   "H3_HUMAN_UNCERTAINTY_SENSITIVITY_REVIEWER_LITERAL": ("H3_LITERAL", True),
                   "H3_HUMAN_UNCERTAINTY_SENSITIVITY_BOUNDARIES_ONLY": ("H3_BOUNDARIES", False)}
    contexts = {}
    for name, (mode, add) in human_names.items():
        hctx = human_context(z, ctx, mode, add)
        contexts[name] = hctx
        with linked_canonicalization(z, edges, conditional=mode.startswith("H3")):
            runs[name] = pl.run(hctx, full)
    # Every gate ablation re-runs the estimator with a new timeline and new price paths.
    for base in ["H1_HUMAN_DECISIVE_CORRECTIONS", "H2_HUMAN_CONSERVATIVE"]:
        hctx = contexts[base]
        with linked_canonicalization(z, edges):
            for gate in pl.GATES:
                runs[base + "_WITHOUT_" + gate.upper()] = pl.run(hctx, dict(full, **{gate: False}))
            runs[base + "_WITHOUT_PRICE_CLOCK_AND_REFERENCE"] = pl.run(hctx, dict(full, price_clock=False, reference=False))
            # Separate data-driven focal/instrument decisions from remaining human semantics.
            e = hctx.events.copy()
            focal = e.support_type.isin(["FOCAL_OR_INSTRUMENT", "INSIDER_TRANSACTION"])
            e.loc[focal, "semantic_status"] = "CONDITIONAL_FOCAL_INSTRUMENT_CONTROL_REMOVED"
            x = pl.Context(e, prices, ctx.calendars, ctx.session_pos, hctx.params)
            runs[base + "_WITHOUT_FOCAL_INSTRUMENT_CONTROL"] = pl.run(x, full)
    records, outs, summaries, curves = [], [], [], []
    for name, r in runs.items():
        if name.startswith("H"):
            # Preserve duplicate identity for a supported NO that means an update,
            # even though semantic exclusion precedes canonicalization in vdq.
            zi = z.drop_duplicates("event_id").set_index("event_id")
            c = r["cohort"]
            c["source_supported_human_canonical_id"] = c.event_id.map(zi.source_supported_human_canonical_id).fillna(c.event_id)
            duplicate = c.event_id.map(zi.human_evidence_status).eq("HUMAN_CONFIRMED_DUPLICATE_OR_UPDATE") & ~c.event_id.eq(c.source_supported_human_canonical_id)
            c.loc[duplicate, "canonical_event_id"] = c.loc[duplicate, "source_supported_human_canonical_id"]
            c.loc[duplicate, "group_role"] = "DUPLICATE_OR_UPDATE"
            c.loc[duplicate, "duplicate_group"] = "G-" + c.loc[duplicate, "canonical_event_id"]
            c.loc[duplicate, "canonicalization_rule"] = "HUMAN_Q5_SOURCE_SUPPORTED_INACTIVE_UPDATE"
            # Gate-off ablations can deliberately retain an update; annotate its
            # identity without changing the ablation's executed eligibility.
            inactive_duplicate = duplicate & ~c.outcome_eligible
            c.loc[inactive_duplicate, "exclusion_reason"] = "DUPLICATE_OR_UPDATE"
        log(f"{name}: N={r['summary']['n']} Rec100={r['summary'].get('km_rec_100', 'NOT_ESTIMABLE')} MRL={r['summary'].get('mrl_full_median', 'NOT_ESTIMABLE')}")
        records.append(r["cohort"].assign(condition=name))
        outs.append(r["outcomes"].assign(condition=name))
        status = ("HISTORICAL_REPRODUCTION" if name.startswith("B") else
                  "HUMAN_CONSERVATIVE_SELECTION_CONDITIONED" if name.startswith("H2") else
                  "HUMAN_INFORMED_UNRESOLVED_BASELINE_MEMBERSHIPS_RETAINED" if name.startswith("H1") else "CONDITIONAL_SENSITIVITY_NOT_ADJUDICATION")
        summaries.append({"condition": name, "evidence_status": status, **r["summary"]})
        if len(r["outcomes"]):
            curves.append(es.km(r["outcomes"].duration, r["outcomes"].recovered).assign(condition=name))
    cohort, outcome = pd.concat(records, ignore_index=True), pd.concat(outs, ignore_index=True)
    summary = pd.DataFrame(summaries)
    save(cohort, "HUMAN_INFORMED_EVENT_REGISTRY.csv")
    save(cohort[[c for c in cohort if c in {"condition", "event_id", "security_id", "ticker", "market", "effective_session", "active", "canonical_event_id", "boundary", "boundary_event_id", "reference_date", "reference_price", "reference_staleness_sessions", "path_len", "n_i", "a_i", "rights_event", "outcome_eligible", "exclusion_reason", "semantic_status", "human_evidence_status", "supported_label", "human_consensus"}]], "HUMAN_INFORMED_EVENT_TIMELINE.csv")
    save(outcome, "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    cohort.to_parquet(ROOT / "HUMAN_INFORMED_OUTCOME_COHORT.parquet", index=False)
    # Status strings are explicit alongside numeric NaNs (numeric schemas remain machine-readable).
    for h in es.H:
        summary[f"km_rec_{h}_status"] = np.where(summary[f"km_rec_{h}_identifiable"].eq(True), "IDENTIFIABLE", "NOT_IDENTIFIABLE")
    summary["rmst100_status"] = np.where(summary.rmst100_identifiable.eq(True), "IDENTIFIABLE", "NOT_IDENTIFIABLE")
    save(summary, "FINAL_HUMAN_REFERENCED_RESULTS.csv")
    save(summary[[c for c in summary if c == "condition" or c == "n" or c.startswith(("km_", "rmst", "risk_", "cens_before_", "rec_by_"))]], "SURVIVAL_IDENTIFIABILITY_HUMAN.csv")
    save(pd.concat(curves, ignore_index=True), "HUMAN_CORRECTED_KM_CURVES.csv")
    flow = cohort.groupby(["condition", "market", "exclusion_reason"], dropna=False).size().rename("n").reset_index()
    save(flow, "HUMAN_CORRECTED_COHORT_FLOW.csv")
    save(outcome.groupby(["condition", "family"]).size().rename("n").reset_index(), "outputs/EVENT_FAMILY_DISTRIBUTIONS.csv")
    save(outcome.groupby(["condition", "security_id"]).size().rename("event_n").reset_index(), "outputs/DEPENDENCE_RECURRENT_EVENT_DIAGNOSTICS.csv")
    save(pd.DataFrame([{"condition": n, "mode": mode, "add_unresolved_candidates": add,
                       "canonical_rules": "C1,C3+Q5_SOURCE_SUPPORTED" if not mode.startswith("H3") else "C1,C3+Q5_CONDITIONAL",
                       "status": "EXECUTED"} for n, (mode, add) in human_names.items()] +
                      [{"condition": "H4_HUMAN_ADJUDICATED_FINAL", "status": "NOT_AVAILABLE", "mode": "NO_FINAL_HUMAN_ADJUDICATION_PROVIDED"}]), "config/CONDITION_DEFINITIONS.csv")
    return runs, summary, ctx, prices


def comparison(runs, summary, z):
    pairs = [("B0_ORIGINAL_FROZEN", "B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY"),
             ("B0_ORIGINAL_FROZEN", "H1_HUMAN_DECISIVE_CORRECTIONS"), ("B0_ORIGINAL_FROZEN", "H2_HUMAN_CONSERVATIVE"),
             ("B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "H1_HUMAN_DECISIVE_CORRECTIONS")]
    pairs += [("H1_HUMAN_DECISIVE_CORRECTIONS", n) for n in runs if n.startswith("H3")]
    tables, changes = [], []
    for left, right in pairs:
        a, b = runs[left], runs[right]
        for metric in sorted(set(a["summary"]) | set(b["summary"])):
            av, bv = a["summary"].get(metric, np.nan), b["summary"].get(metric, np.nan)
            if isinstance(av, (int, float, np.number)) and isinstance(bv, (int, float, np.number)):
                delta = float(bv) - float(av)
                tables.append({"from_condition": left, "to_condition": right, "metric": metric, "from_value": av, "to_value": bv,
                               "absolute_change": delta, "percentage_point_change": delta * 100 if metric.startswith("km_rec_") or metric == "relapse_rate" else np.nan,
                               "relative_change": delta / abs(av) if av and np.isfinite(av) else np.nan})
        ca, cb = a["cohort"].set_index("event_id"), b["cohort"].set_index("event_id")
        oa, ob = a["outcomes"].set_index("event_id"), b["outcomes"].set_index("event_id")
        label = z.drop_duplicates("event_id").set_index("event_id")
        for eid in sorted(set(ca.index) | set(cb.index)):
            aa = ca.loc[eid] if eid in ca.index else pd.Series(dtype=object)
            bb = cb.loc[eid] if eid in cb.index else pd.Series(dtype=object)
            x = {"from_condition": left, "to_condition": right, "event_id": eid,
                 "previous_status": aa.get("exclusion_reason", "NOT_IN_REGISTRY") or "OUTCOME_ELIGIBLE",
                 "new_status": bb.get("exclusion_reason", "NOT_IN_REGISTRY") or "OUTCOME_ELIGIBLE",
                 "previous_boundary": aa.get("boundary", ""), "new_boundary": bb.get("boundary", ""),
                 "previous_reference": aa.get("reference_price", np.nan), "new_reference": bb.get("reference_price", np.nan),
                 "previous_path_len": aa.get("path_len", np.nan), "new_path_len": bb.get("path_len", np.nan),
                 "human_evidence": label.loc[eid, "human_evidence_status"] if eid in label.index else "NOT_HUMAN_LABELED",
                 "price_evidence": "RECOMPUTED_SOURCE_BASED_CLOCK_REFERENCE_AND_DISCONTINUITY_FLAGS"}
            matched = eid in oa.index and eid in ob.index
            x["matched_eligible_event"] = matched
            for metric in ["mrl_full", "duration", "c_full", "t_bottom", "rec_obs", "relapse", "censor"]:
                av = oa.at[eid, metric] if eid in oa.index else np.nan
                bv = ob.at[eid, metric] if eid in ob.index else np.nan
                x["previous_" + metric], x["new_" + metric] = av, bv
            x["timeline_boundary_changed"] = str(x["previous_boundary"]) != str(x["new_boundary"])
            x["price_path_changed"] = matched and any(str(x["previous_" + m]) != str(x["new_" + m]) for m in ["c_full", "mrl_full", "duration"])
            x["change_type"] = ("WITHIN_RETAINED_PATH" if x["price_path_changed"] else "UNCHANGED_RETAINED_PATH") if matched else (
                "COHORT_ADDITION" if eid in ob.index else "COHORT_REMOVAL" if eid in oa.index else "INELIGIBLE_BOTH")
            x["reason"] = "NEXT_PRIMARY_RECONSTRUCTION_AND_QC_INTERACTION" if x["timeline_boundary_changed"] else x["human_evidence"]
            changes.append(x)
    save(pd.DataFrame(tables), "BASELINE_VS_HUMAN_CORRECTED.csv")
    save(pd.DataFrame(changes), "EVENT_LEVEL_CHANGE_ATTRIBUTION.csv")
    abl = summary[summary.condition.str.contains("_WITHOUT_") & summary.condition.str.startswith(("H1", "H2"))].copy()
    zidx = z[z.set.eq("REGISTRY_107")].set_index("event_id")
    extra = []
    for name in abl.condition:
        base = name.split("_WITHOUT_")[0]
        r, s = runs[name], runs[base]
        elig = set(r["outcomes"].event_id)
        truth = zidx.supported_label
        # Counts describe human-reference errors retained in an ablated outcome cohort, not gold truth.
        invalid = set(zidx.index[truth.eq("NO")])
        unresolved = set(zidx.index[~truth.isin(["YES", "NO"])])
        extra.append({"condition": name, "cohort_delta_from_integrated": len(r["outcomes"]) - len(s["outcomes"]),
                      "supported_invalid_records_in_outcome_cohort": len(elig & invalid), "unresolved_records_in_outcome_cohort": len(elig & unresolved),
                      "confirmed_false_positives": "SEE_GATE_SPECIFIC_CONFUSION_MATRICES",
                      "confirmed_false_negatives": "NOT_IDENTIFIED_FULL_POPULATION",
                      "canonicalization_changes": int(r["cohort"].group_role.eq("DUPLICATE_OR_UPDATE").sum()),
                      "interaction": "NOT_ADDITIVE; shared clock/reference effects; focal and semantic controls overlap",
                      "scope": "PARTIAL_ASSESSMENT; human semantic reference is incomplete"})
    abl = abl.merge(pd.DataFrame(extra), on="condition", validate="one_to_one")
    save(abl, "QC_ABLATION_HUMAN.csv")


def main():
    lock = historical_integrity()
    d = validate_workbook(ROOT / "inputs/label.xlsx")
    agreement(d)
    log("Workbook identity, values, groups and sanity counts validated before sealed-key join")
    z, sample = load_key_after_validation(d)
    z, edges = audit_sources(z, sample)
    z = evidence_screen(z, edges)
    log("Human evidence states: " + str(z.human_evidence_status.value_counts().to_dict()))
    detection(z)
    completeness(z, sample)
    runs, summary, ctx, prices = run_all(z, edges)
    comparison(runs, summary, z)
    env = {"python": sys.version, "platform": platform.platform(), "numpy": np.__version__, "pandas": pd.__version__,
           "reviewer_independence": CFG["reviewer_independence"], "openscience": CFG["openscience"],
           "workbook_sha256": sha(ROOT / "inputs/label.xlsx"), "historical_semantic_rules_changed": False}
    (ROOT / "ENVIRONMENT_MANIFEST.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    log("Executed all label analyses, historical and human conditions and ablations; independent reconciliation follows")


if __name__ == "__main__":
    main()
