"""Population-level counts of QC2/QC3 patterns across all 25,657 in-scope disclosures (context for coverage)."""
import sys, json; sys.path.insert(0, '.')
import pandas as pd
from vdq import io, lexicon as lx, registry_qc as rq
pop = io.population()
rows = []
for x in pop.itertuples():
    t = lx.nfc(x.headline_or_description); d = rq.semantic_decision(x.headline_or_description, '')
    rows.append({'market': x.market, 'primary': x.primary_shock_final == 'True',
                 'warrant_admin': bool(lx.WARRANT_INSTRUMENT.search(t) and lx.LISTING_ADMIN.search(t)),
                 'insider': d.subject == 'INSIDER_OR_RELATED_PARTY', 'rights_concept': 'RIGHTS_OFFERING' in d.concepts,
                 'any_concept': bool(d.concepts), 'routine': bool(d.routine_type)})
df = pd.DataFrame(rows)
out = {'population': len(df), 'by_market': df.groupby('market').size().to_dict()}
for c in ['warrant_admin', 'insider', 'rights_concept', 'any_concept', 'routine']:
    out[c] = {'all': int(df[c].sum()), 'among_frozen_primaries': int((df[c] & df.primary).sum())}
led = pd.read_csv('outputs/EVENT_ADJUDICATION_LEDGER.csv')
out['registry_adjudication'] = led.adjudication_status.value_counts().to_dict()
out['registry_review_queue'] = int(led.human_review_queue.sum())
out['registry_invalid_by_routine_type'] = led[led.rule_semantic_status == 'CONFIRMED_INVALID'].rule_routine_type.value_counts().to_dict()
out['rights_rows_frozen'] = 41
json.dump(out, open('outputs/POPULATION_PATTERN_COUNTS.json', 'w'), indent=1); print(json.dumps(out, indent=1))
