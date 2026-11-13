"""Build the citation-to-claim ledger: one row per (citation instance, key).

Existence/metadata evidence comes from the retrieved records (records.json/rec2.json) and the
citation-verification skill report; claim-support evidence is the passage consulted (abstract,
full text, or bibliographic record) recorded below. Exit 1 if any cited key lacks evidence,
any bib entry is uncited, or any claim is not marked supported."""
import csv
import json
import re
import sys
from pathlib import Path

tex = Path(sys.argv[1]).read_text(encoding='utf-8')
bib = Path(sys.argv[2]).read_text(encoding='utf-8')
verify = json.loads(Path(sys.argv[3]).read_text(encoding='utf-8'))
out = Path(sys.argv[4])

EVID = {
 'fama1969': ('Crossref/OpenAlex record; RePEc record (pp. 1-21)', 'Title: price adjustment to new information (the original event-study design)', 'Used only for: event studies measure price adjustment to new information.'),
 'brown1985': ('Crossref record (short title) + full-text PDF hosted by a faculty page + EconBiz record (subtitle)', 'Full text: daily returns depart from normality; nonsynchronous trading discussed (citing Scholes-Williams)', 'Claim: daily-return designs must cope with non-normal returns and nonsynchronous trading.'),
 'kothari2007': ('Crossref record (title carries acknowledgement footnote) + book chapter full text (BU-hosted)', 'Chapter: short-horizon methods quite reliable; long-horizon methods still have serious limitations', 'Claim: short-horizon reliable, long-horizon fragile.'),
 'ball1988': ('Crossref + Semantic Scholar TLDR', 'Event-study method allowing a random event date', 'Claims: event-date uncertainty requires explicit modeling.'),
 'scholes1977': ('Crossref record', 'Title-level: estimating betas from nonsynchronous data', 'Claims narrowed to nonsynchronous trading/stale observations as a known measurement issue.'),
 'maynes1993': ('Crossref record (corrected DOI 10.1016/0378-4266(93)90085-R) + RePEc/secondary descriptions', 'Thinly traded stocks in event studies; trade-to-trade handling of no-trade periods', 'Claims: thin trading needs procedures for periods without trades; stale rows advance clocks.'),
 'ince2006': ('Crossref + OpenAlex abstract', 'Abstract: naive use of TDS data can have a large impact on inferences; screening fixes it', 'Claims: database artifacts change inferences; screening needed.'),
 'shumway1997': ('Crossref + OpenAlex abstract', 'Abstract: delisting bias; omitted delisting returns are large', 'Claim: omitted observations/delisting bias distort results.'),
 'brown1992': ('Crossref + OpenAlex abstract', 'Abstract: survivorship bias distorts performance studies', 'Claim: survivorship bias distorts results.'),
 'loughran2011': ('Crossref + OpenAlex abstract', 'Abstract: general word lists misclassify common words in financial text', 'Claim: domain-specific financial text; general lists misclassify.'),
 'loughran2016': ('Crossref + OpenAlex abstract', 'Abstract: textual analysis substantially less precise than quantitative methods', 'Claim: textual measures less precise.'),
 'zheng2019': ('Crossref + ACL Anthology abstract', 'Abstract: event arguments scatter across sentences; multiple event mentions per document (Chinese financial announcements)', 'Claim: document-level financial EE must handle scattered arguments and multiple events.'),
 'fellegi1969': ('Crossref + OpenAlex abstract', 'Abstract: link / non-link / possible-link decision when evidence insufficient', 'Claim: record linkage with explicit possible-link decision.'),
 'elmagarmid2007': ('Crossref + OpenAlex abstract', 'Abstract: duplicate records do not share a common key', 'Claim: duplicates without a shared key are common.'),
 'wang1996': ('Crossref + OpenAlex abstract', 'Abstract: data quality broader than accuracy', 'Claim: quality has dimensions beyond accuracy.'),
 'sambasivan2021': ('Crossref + OpenAlex abstract', 'Abstract: data cascades = compounding downstream effects from data issues', 'Claim: upstream data problems compound downstream.'),
 'schelter2018': ('Crossref + OpenAlex abstract', "Abstract: declarative API, 'unit tests' for data", 'Claim: quality constraints tested like code; data-validation systems.'),
 'buneman2001': ('Crossref record (ICDT 2001, LNCS)', 'Title-level: why- and where-provenance characterization', 'Claim narrowed to: provenance distinguishes why and where data originated.'),
 'kaufman2012': ('Crossref (title + subtitle field) + OpenAlex abstract', 'Abstract: leakage = target information not legitimately available', 'Claims: leakage corrupts measured performance; development sample cannot serve as held-out test.'),
 'northcutt2021': ('arXiv record 2103.14749 (journal_ref NeurIPS 2021 D&B track)', 'Title/abstract: label errors in test sets destabilize benchmarks', 'Claim: label errors in test sets change benchmark conclusions.'),
 'artstein2008': ('Crossref + OpenAlex abstract', 'Abstract: survey of inter-coder agreement measurement', 'Claim: genuine reference labels/agreement needed before accuracy claims.'),
 'kaplan1958': ('Crossref + OpenAlex abstract', 'Abstract: product-limit under losses; assumes lifetime independent of loss time', 'Claims: KM handles right censoring under independence; independent-censoring caveat.'),
 'royston2013': ('Crossref + OpenAlex abstract', 'Abstract: RMST = area under survival curve up to a time point', 'Claim: RMST summarizes curve up to chosen horizon.'),
 'tian2020': ('Crossref + OpenAlex abstract', 'Abstract: RMST window choice; inference up to t <= largest follow-up time under censoring condition', 'Claims: RMST inference depends on horizon vs follow-up; carried-forward values beyond support are unsupported.'),
 'cameron2008': ('Crossref + OpenAlex abstract', 'Abstract: tests over-reject with few (5-30) clusters', 'Claims: few-cluster inference unreliable; bootstrap intervals approximate.'),
}

bib_keys = re.findall(r'@\w+\{([^,]+),', bib)
body = tex.split('\\begin{document}', 1)[1]
plain = re.sub(r'\s+', ' ', body)
sentences = re.split(r'(?<=[.;:])\s+(?=[A-Z(\\])', plain)
rows, cited = [], set()
entries = verify if isinstance(verify, list) else verify.get('entries', [])
vstat = {e['key']: e['status'] for e in entries if isinstance(e, dict) and 'key' in e}
# Automated 'mismatch' flags that were manually resolved as title-truncation false positives:
RESOLVED = {
 'brown1985': "verified (manual): Crossref stores only the short title 'Using daily stock returns'; subtitle confirmed from full text and EconBiz; DOI, authors, year, volume, pages match",
 'kothari2007': 'verified (manual): Crossref title has an acknowledgement footnote appended; DOI, authors, year, pages match',
 'kaufman2012': "verified (manual): Crossref keeps 'Formulation, detection, and avoidance' in the subtitle field; DOI, authors, year match",
}
for k, v in RESOLVED.items():
    if vstat.get(k) == 'mismatch':
        vstat[k] = v
for si, s in enumerate(sentences):
    for grp in re.findall(r'\\cite\{([^}]+)\}', s):
        for k in [x.strip() for x in grp.split(',')]:
            cited.add(k)
            ev = EVID.get(k)
            claim = re.sub(r'\\cite\{[^}]+\}', '[*]', s)
            claim = re.sub(r'\\[a-zA-Z]+\{([^}]*)\}', r'\1', claim)[:400]
            rows.append(dict(instance=len(rows) + 1, key=k, claim_sentence=claim,
                             existence_evidence=ev[0] if ev else '', support_evidence=ev[1] if ev else '',
                             scope_note=ev[2] if ev else '', verifier_status=vstat.get(k, ''),
                             support_status='SUPPORTED' if ev else 'MISSING_EVIDENCE'))
with out.open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
uncited = sorted(set(bib_keys) - cited); missing = sorted(cited - set(bib_keys)); noev = sorted(k for k in cited if k not in EVID)
print(f'citation instances={len(rows)} unique cited keys={len(cited)} bib entries={len(bib_keys)}')
print('uncited bib entries:', uncited, '| cited but not in bib:', missing, '| keys without evidence:', noev)
sys.exit(1 if (uncited or missing or noev) else 0)
