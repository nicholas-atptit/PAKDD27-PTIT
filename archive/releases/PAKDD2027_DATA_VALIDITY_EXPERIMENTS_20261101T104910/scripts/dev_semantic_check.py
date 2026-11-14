import sys; sys.path.insert(0, '.')
import pandas as pd
from vdq import io, registry_qc as rq
f = io.frozen(); r = f['frozen_primary_registry']; pi = f['frozen_price_integrity'].set_index('event_id')
bodies = io.vn_bodies()
rows = []
for x in r.itertuples():
    fam = pi.v7_event_family.get(x.event_id, '') or x.event_family
    d = rq.semantic_decision(x.headline_or_description, fam, bodies.get(x.event_id, ""), issuer=x.issuer_name, ticker=x.ticker)
    rows.append((x.market, x.ticker, x.event_date, fam, d.status, d.corrected_family, d.rights_subtype, ';'.join(d.reasons), x.headline_or_description[:90]))
df = pd.DataFrame(rows, columns=['mkt','tic','date','fam','status','corr_fam','rights','reasons','head'])
pd.set_option('display.width', 330); pd.set_option('display.max_colwidth', 95); pd.set_option('display.max_rows', 200)
print(df.status.value_counts().to_dict())
print(df[(df.status != 'CONFIRMED_VALID')].drop(columns=[]).to_string(index=False))
