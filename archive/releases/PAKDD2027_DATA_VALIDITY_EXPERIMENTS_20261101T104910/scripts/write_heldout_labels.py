"""Provisional AI-adjudicated labels for the blinded held-out sample (adjudicator: Claude, AI; NOT human-verified).
Codes: P = describes a qualifying, realized, issuer-level V7 ontology event (Y/N/U); I = notice of a trade or holding change in
the issuer's securities by an insider, related party or substantial shareholder; W = warrant/derivative-instrument
administration (listing, expiry, exercise, adjustment); D = routine debt documentation (issuance, payment, facility, maturity).
Labels were assigned from the blinded file (market, ticker, date, headline only) without detector outputs."""
import csv
RAW = """
H000 N N N Y|H001 N Y N N|H002 N N N N|H003 U N N N major contract or tariff agreement, scope unclear|H004 N Y N N|H005 N N N Y
H006 U N N N capital restructuring record date under rehabilitation plan|H007 N N N N|H008 U N N N tender offer for affiliate securities, focal issuer unclear
H009 N N N N|H010 N N N Y|H011 N N N N|H012 N N N N|H013 N N N N|H014 Y N N N PKPU insolvency proceeding against issuer|H015 N N N N|H016 N Y N N
H017 N N N N|H018 N N N N|H019 N N N N|H020 N N N N|H021 U N N N proposed major acquisition|H022 N N N N|H023 N N N N
H024 Y N N N administrative court order in material dispute|H025 N N N N|H026 N N N N|H027 N N N N|H028 N N N N|H029 U N N N rating report, action unclear
H030 U N N N acquisition by subsidiary, materiality unclear|H031 N N N Y|H032 N N N N|H033 N N N N|H034 N N N N|H035 N N N N|H036 N N N Y
H037 U N N Y bondholder meeting during debt distress|H038 N N N N|H039 N N N N|H040 N N N Y|H041 U N N N proposed acquisition|H042 U N N Y bondholder meeting adjourned, high-risk bonds
H043 N Y N N|H044 U N N N rating report for distressed issuer|H045 N N N N|H046 N N N N|H047 U N N N court decision, content unknown|H048 N N N N|H049 N N N N
H050 N Y N N|H051 N N N Y|H052 N N N N|H053 U N N N merger plan|H054 N N N N|H055 N N N Y|H056 N N N N|H057 N N N Y|H058 U N N N shareholding restructuring
H059 U N N N proposed acquisition|H060 N N N N|H061 U N N N rating report|H062 N N N N|H063 N Y N N|H064 U N N N acquisition of subsidiary|H065 N N N N
H066 N N N Y|H067 N N N N|H068 U N N N proposed acquisition|H069 Y N N N rights offering subscription documents|H070 U N N N tender offer, object unclear
H071 U N N Y bondholder meeting during distress|H072 N N N Y|H073 Y N N N PKPU insolvency petition|H074 N N N N|H075 Y N N N important contract acquired
H076 N N N N|H077 N N N N|H078 N N N N|H079 N N N Y|H080 N Y N N|H081 N N N N|H082 Y N N N issuer rights offering record date|H083 N N N N|H084 N N N N
H085 U N N N IFA report on amalgamation (process update)|H086 N Y N N|H087 N N N N|H088 Y N N N result of takeover tender offer|H089 N N N N
H090 N N N Y|H091 N Y N N|H092 N Y N N|H093 U N N N rating report|H094 N N N Y|H095 U N N N proposed acquisition|H096 N Y N N|H097 N N N N|H098 N N N Y
H099 N Y N N|H100 N Y N N|H101 N Y N N|H102 N N N N|H103 U N N N proposed acquisition|H104 N N N Y|H105 N N N N|H106 U N N N proposed acquisition
H107 N N N N|H108 N N N N|H109 Y N N N major long-term contract|H110 N N N N|H111 N N N N|H112 Y N N N amended takeover tender offer (update of registered event)
H113 N N N Y|H114 U N N N proposed JV acquisition|H115 N N N N|H116 U N N N acquisition of subsidiaries|H117 N N N N|H118 N N N Y|H119 N N N N|H120 N N N N
H121 N N N N|H122 U N N N court proceedings on blacklist sanction|H123 N N N N|H124 N N N N|H125 N N N N|H126 U N N N rating report|H127 N N N Y|H128 N N N N
H129 N Y N N|H130 N N N N|H131 N N N N|H132 N N N N|H133 N N N N|H134 U N N N acquisition of indirect subsidiary|H135 N N N N|H136 N N N Y|H137 N N N N
H138 N Y N N|H139 N N N N|H140 N N Y N|H141 N N N N|H142 U N N N proposed acquisition|H143 U N N N litigation developments, not a judgment
H144 Y N N N securities-regulator administrative penalty|H145 N N N N|H146 N N N N|H147 N N N Y|H148 Y N N N court refuses to annul arbitral award
H149 Y N N N PKPU insolvency proceeding|H150 N Y N N|H151 N N N N|H152 N N N N|H153 N N N N|H154 N N N N|H155 N N N N|H156 N N N N|H157 N Y N N
H158 N N N N|H159 N N N N|H160 U N N N sale and purchase agreement by subsidiary|H161 N Y N N|H162 N Y N N|H163 N N N N|H164 N N N Y|H165 N N N N
H166 U N N N acquisition of shares in TNS|H167 N Y N N|H168 N N N N|H169 Y N N N customs administrative penalty|H170 N N N N|H171 N N N N|H172 N N N N
H173 N N Y N|H174 U N N N merger of subsidiary|H175 Y N N N PKPU insolvency proceeding
"""
rows = []
for item in RAW.replace('\n', '|').split('|'):
    item = item.strip()
    if not item:
        continue
    parts = item.split(' ', 5)
    rows.append({'eval_id': parts[0], 'P_primary_under_ontology': parts[1], 'I_insider_or_holder_trade': parts[2],
                 'W_warrant_admin': parts[3], 'D_routine_debt_doc': parts[4], 'note': parts[5] if len(parts) > 5 else '',
                 'adjudicator': 'Claude (AI) provisional; not human-verified'})
assert len(rows) == 176 and len({r['eval_id'] for r in rows}) == 176, len(rows)
with open('evidence/HELDOUT_AI_ADJUDICATION_LABELS.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('labels', len(rows))
