import sys, json; sys.path.insert(0, '.')
import pandas as pd
from vdq import io, price_qc, pipeline as pl
params = json.load(open(sys.argv[1] if len(sys.argv)>1 else 'config/qc_params_v1.json'))
pr = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
ctx = pl.build_context(params, pr)
r = pl.run(ctx, pl.CONDITIONS['B5_INTEGRATED_CORRECTED']); c = r['cohort']
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 80)
g = c[c.group_size.fillna(1).astype(float) > 1] if 'group_size' in c else c[c.duplicate_group.duplicated(keep=False)]
g = c[c.duplicate_group.isin(c[c.group_role=='DUPLICATE_OR_UPDATE'].duplicate_group)]
print(g.sort_values(['duplicate_group','effective_session'])[['ticker','effective_session','group_role','canonicalization_rule','semantic_status','exclusion_reason','headline']].to_string(index=False))
print(c[c.exclusion_reason.str.startswith('REFERENCE')][['ticker','event_date','reference_date','reference_class','reference_staleness_sessions']].to_string(index=False))
