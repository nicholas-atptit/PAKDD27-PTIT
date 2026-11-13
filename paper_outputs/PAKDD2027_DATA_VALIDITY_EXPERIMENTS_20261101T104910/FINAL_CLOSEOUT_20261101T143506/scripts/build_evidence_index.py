"""Link every judged record (107 registry rows, 176 held-out rows) to its raw official exchange record and to
corroborating same-security official records, then assign an evidence tier to each judgment.

Evidence tiers (deterministic, see EVIDENCE_TIER_DEFINITIONS in the report):
  T1_OBJECTIVE_SOURCE_ATTRIBUTE   the judgment follows from a verbatim, objective attribute of the authoritative record
                                  (instrument code, named insider subject + transaction, explicit loan/borrowing subject,
                                  identical duplicate text, identical named target), corroborated where stated
  T2_SOURCE_TEXT_PLUS_ONTOLOGY    source text is explicit, but mapping it to the frozen ontology needs interpretation
  T3_AI_JUDGMENT_CONTEXT_NEEDED   needs context absent from the record (materiality, realization, focal entity, process links)
  T4_INSUFFICIENT_SOURCE          the authoritative record is not available or is a generic category label only
No tier is human validation. All labels remain AI-assisted; T1 is the only tier whose correctness a reader can verify
from the quoted source alone.
"""
from __future__ import annotations

import glob
import html
import json
import re
import sys
from pathlib import Path

import pandas as pd

CO = Path(__file__).resolve().parents[1]
WS = CO.parent
sys.path.insert(0, str(WS))
from vdq import io, lexicon as lx  # noqa: E402

RAW = io.V6 / "raw_acquisition" / "events" / "official"
LIFECYCLE = re.compile(r"last trading day|final exercise|results of the exercise|expir|request for suspension|delist", re.I)
RESUME = re.compile(r"resum|lifting of|removal of .* from possible delisting", re.I)


def clean(s) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", str(s or ""))).split())


def load_raw() -> pd.DataFrame:
    rows = []
    for f in glob.glob(str(RAW / "*" / "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        for r in d.get("records") or []:
            raw = r.get("raw") or {}
            att = "; ".join(a.get("OriginalFilename", "") for a in raw.get("Attachments", []) if isinstance(a, dict)) if isinstance(raw.get("Attachments"), list) else ""
            rows.append({"security_id": r.get("security_id") or d.get("security_id"), "market": d.get("market"), "ticker": d.get("ticker"),
                         "title": r.get("title", ""), "published_local": str(r.get("published_at_exchange_local", ""))[:19],
                         "category": r.get("category", ""), "raw_category": raw.get("catId", raw.get("AnnouncementType", "")),
                         "summary": clean(raw.get("summary") or raw.get("description") or ""), "attachments": att,
                         "url": r.get("url") or raw.get("url") or "", "provider": r.get("provider", ""),
                         "file": str(Path(f).relative_to(io.ROOT)), "acquisition_status": d.get("acquisition_status")})
    # Vietnamese registry candidates were captured from the HOSE official security-disclosure API (A32 provenance:
    # title, body text, source record hash); the V6 feed does not hold those 2024+ records.
    prov = io.read_csv(io.VN_PROVENANCE)
    for r in prov.itertuples():
        rows.append({"security_id": r.security_id, "market": "Vietnam", "ticker": r.ticker, "title": r.title_vi,
                     "published_local": str(pd.Timestamp(r.publication_timestamp).tz_convert("Asia/Ho_Chi_Minh"))[:19],
                     "category": r.category_vi, "raw_category": "", "summary": clean(r.body_vi), "attachments": "",
                     "url": f"HOSE record_id {r.record_id} (source_record_sha256 {r.source_record_sha256[:16]}...)",
                     "provider": "HOSE_OFFICIAL_SECURITY_DISCLOSURE_API_A32_PROVENANCE",
                     "file": str(io.VN_PROVENANCE.relative_to(io.ROOT)), "acquisition_status": "A32_CAPTURED"})
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df.published_local.str[:10], errors="coerce")
    df["ntitle"] = df.title.map(lx.normalize_headline)
    return df


def match(raw_by_sec: dict, sid: str, headline: str, date: str):
    g = raw_by_sec.get(sid)
    if g is None or not len(g):
        return None
    nt = lx.normalize_headline(headline)
    d = pd.Timestamp(date)
    cand = g[(g.ntitle == nt) & ((g.date - d).abs() <= pd.Timedelta(days=3))]
    if not len(cand):
        cand = g[(g.ntitle.str[:60] == nt[:60]) & ((g.date - d).abs() <= pd.Timedelta(days=3))]
    return cand.iloc[0] if len(cand) else None


def corroboration(raw_by_sec: dict, sid: str, headline: str, date: str) -> str:
    g = raw_by_sec.get(sid)
    if g is None:
        return ""
    d = pd.Timestamp(date)
    out = []
    for code in re.findall(r"[A-Z0-9]{2,10}-W\d+", headline):
        hits = g[g.title.str.contains(re.escape(code)) & g.title.str.contains(LIFECYCLE) & ((g.date - d).abs() <= pd.Timedelta(days=60))]
        out += [f"[{r.date.date()}] {r.title[:110]}" for r in hits.itertuples()][:4]
    if re.search(r"resum|Fulfillment of Qualifications", headline, re.I) or "THAI" in str(g.ticker.iat[0]):
        hits = g[g.title.str.contains(RESUME) & ((g.date - d).abs() <= pd.Timedelta(days=30))]
        out += [f"[{r.date.date()}] {r.title[:140]}" for r in hits.itertuples()][:3]
    for key in lx.entity_keys(headline):
        hits = g[g.title.str.upper().str.contains(re.escape(key)) & ((g.date - d).abs() <= pd.Timedelta(days=200))]
        out += [f"[{r.date.date()}] {r.title[:110]}" for r in hits.itertuples() if lx.normalize_headline(r.title) != lx.normalize_headline(headline)][:4]
    return " || ".join(dict.fromkeys(out))


def registry_tier(row, src_found: bool) -> tuple[str, str]:
    st, rr, rt = row.adjudication_status, str(row.rule_reasons), str(row.canonicalization_rule)
    if row.market == "Malaysia" and not src_found:
        return "T4_INSUFFICIENT_SOURCE", "No V6 raw Bursa record (provider HTTP 403); judgment rests on the sealed Bursa headline only"
    if st == "CONFIRMED_INVALID" and row.rule_routine_type == "MINOR_SHAREHOLDING_NOTIFICATION":
        return "T1_OBJECTIVE_SOURCE_ATTRIBUTE", "Source title/summary names an insider or related party as the transacting subject"
    if st == "CONFIRMED_INVALID" and row.rule_routine_type == "ADMINISTRATIVE_LISTING_NOTICE":
        return ("T1_OBJECTIVE_SOURCE_ATTRIBUTE" if row.corroboration else "T2_SOURCE_TEXT_PLUS_ONTOLOGY",
                "Warrant instrument code in the official title" + ("; warrant expiry lifecycle records corroborate" if row.corroboration else ""))
    if st == "CONFIRMED_INVALID" and row.rule_routine_type == "ROUTINE_DEBT_DOCUMENTATION":
        return "T1_OBJECTIVE_SOURCE_ATTRIBUTE", "Official title and summary state approval of borrowings; no fire/explosion concept in the record"
    if st == "DUPLICATE_OR_UPDATE" and rt.startswith(("C1", "C3")):
        return "T1_OBJECTIVE_SOURCE_ATTRIBUTE", f"{rt}: identical text or identical named target/case in the official records"
    if st == "DUPLICATE_OR_UPDATE":
        return "T3_AI_JUDGMENT_CONTEXT_NEEDED", f"{rt}: linking requires process context (same session, results notice, or short window)"
    if st == "REQUIRES_HUMAN_REVIEW":
        return "T3_AI_JUDGMENT_CONTEXT_NEEDED", rr
    if st == "WRONG_EVENT_FAMILY":
        return "T2_SOURCE_TEXT_PLUS_ONTOLOGY", rr
    return "T2_SOURCE_TEXT_PLUS_ONTOLOGY", "Official title names a qualifying ontology concept; materiality/realization not separately verified"


def heldout_tier(row) -> tuple[str, str]:
    p = row.P_primary_under_ontology
    if p == "U":
        return "T3_AI_JUDGMENT_CONTEXT_NEEDED", row.note
    if p == "Y":
        return "T2_SOURCE_TEXT_PLUS_ONTOLOGY", row.note
    if any(getattr(row, c) == "Y" for c in ("I_insider_or_holder_trade", "W_warrant_admin", "D_routine_debt_doc")):
        return "T1_OBJECTIVE_SOURCE_ATTRIBUTE", "Routine type is explicit in the title"
    return "T2_SOURCE_TEXT_PLUS_ONTOLOGY", "Title read as routine or non-qualifying; ontology interpretation"


def main():
    raw = load_raw()
    raw_by_sec = {k: g for k, g in raw.groupby("security_id")}
    led = pd.read_csv(WS / "outputs/EVENT_ADJUDICATION_LEDGER.csv", dtype=str, keep_default_na=False)
    reg = io.frozen()["frozen_primary_registry"].set_index("event_id")
    rows = []
    for x in led.itertuples():
        sid, ts = reg.loc[x.event_id, "security_id"], reg.loc[x.event_id, "event_timestamp"]
        m = match(raw_by_sec, sid, x.headline, x.event_date)
        x = x._replace()
        cor = corroboration(raw_by_sec, sid, x.headline, x.event_date)
        rec = {"set": "REGISTRY_107", "record_id": x.event_id, "market": x.market, "ticker": x.ticker, "event_date": x.event_date,
               "official_title": x.headline, "raw_source_found": m is not None,
               "raw_source_file": m.file if m is not None else "", "raw_url": m.url if m is not None else "",
               "raw_summary": (m.summary[:400] if m is not None else ""), "raw_attachments": (m.attachments[:300] if m is not None else ""),
               "corroboration": cor, "ai_judgment": x.adjudication_status, "ai_corrected_family": x.corrected_family,
               "ai_reference_label": x.reference_label_ai, "rule_reasons": x.rule_reasons}
        tier, basis = registry_tier(pd.Series({**x._asdict(), "corroboration": cor}), m is not None)
        rec.update({"evidence_tier": tier, "evidence_basis": basis})
        rows.append(rec)
    key = pd.read_csv(WS / "evidence/HELDOUT_SAMPLE_KEY.csv", dtype=str, keep_default_na=False)
    lab = pd.read_csv(WS / "evidence/HELDOUT_AI_ADJUDICATION_LABELS.csv", dtype=str, keep_default_na=False)
    pop = io.population().set_index("event_id_v9")
    for x in key.merge(lab, on="eval_id").itertuples():
        sid = pop.loc[x.event_id_v9, "security_id"]
        m = match(raw_by_sec, sid, x.headline_or_description, x.event_date)
        tier, basis = heldout_tier(x)
        if x.market == "Malaysia" and m is None and tier != "T1_OBJECTIVE_SOURCE_ATTRIBUTE":
            tier, basis = "T4_INSUFFICIENT_SOURCE", basis + "; no V6 raw Bursa record (HTTP 403)"
        rows.append({"set": "HELDOUT_176", "record_id": x.eval_id, "market": x.market, "ticker": x.ticker, "event_date": x.event_date,
                     "official_title": x.headline_or_description, "raw_source_found": m is not None,
                     "raw_source_file": m.file if m is not None else "", "raw_url": m.url if m is not None else "",
                     "raw_summary": (m.summary[:400] if m is not None else ""), "raw_attachments": (m.attachments[:300] if m is not None else ""),
                     "corroboration": corroboration(raw_by_sec, sid, x.headline_or_description, x.event_date),
                     "ai_judgment": f"P={x.P_primary_under_ontology};I={x.I_insider_or_holder_trade};W={x.W_warrant_admin};D={x.D_routine_debt_doc}",
                     "ai_corrected_family": "", "ai_reference_label": x.P_primary_under_ontology, "rule_reasons": x.note,
                     "evidence_tier": tier, "evidence_basis": basis, "stratum": x.stratum, "population_event_id": x.event_id_v9})
    out = pd.DataFrame(rows)
    out.to_csv(CO / "outputs/SOURCE_EVIDENCE_INDEX.csv", index=False)
    raw[raw.security_id.isin(out.loc[out.set == "REGISTRY_107", "record_id"].map(lambda e: reg.loc[e, "security_id"]))][
        ["security_id", "ticker", "date", "title", "category", "url", "file"]].to_csv(CO / "evidence/RAW_OFFICIAL_RECORDS_REGISTRY_SECURITIES.csv", index=False)
    print(out.groupby(["set", "evidence_tier"]).size().to_string())
    print("raw source found:", out.groupby("set").raw_source_found.mean().round(3).to_dict())
    print("raw records loaded:", len(raw), raw.groupby("market").size().to_dict())


if __name__ == "__main__":
    main()
