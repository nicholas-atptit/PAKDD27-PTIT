import sys, json; sys.path.insert(0, '.')
import pandas as pd
from vdq import io, price_qc, pipeline as pl
params = json.load(open('config/qc_params_v1.json'))
pr = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
bad = pr[~pr.clock_eligible]
print(bad.groupby(['market','ticker','validity_class']).agg(n=('date','size'),start=('date','min'),end=('date','max')).to_string())
print(pr[pr.validity_class=='CORPORATE_ACTION_UNRESOLVED'][['ticker','date','analysis_close','validity_reason']])
ctx = pl.build_context(params, pr)
for name, g in {**pl.CONDITIONS, **pl.ABLATIONS}.items():
    r = pl.run(ctx, g); s = r['summary']
    print(f"{name:40s} n={s['n']:3d} secs={s.get('securities')} rec={s.get('recoveries')} R@20={s.get('km_rec_20',0):.4f} R@100={s.get('km_rec_100',0):.4f} MRL={s.get('mrl_full_median',0):.4f} RMST={s.get('rmst100')} relapse={s.get('relapse_n')}/{s.get('relapse_den')} obs1={s.get('recovered_at_obs1')}")
    print('   ', r['cohort'].exclusion_reason.value_counts().to_dict())
r = pl.run(ctx, pl.CONDITIONS['B5_INTEGRATED_CORRECTED'], include_review=False); s = r['summary']
print('B5_STRICT_NO_REVIEW', s['n'], round(s['km_rec_100'],4), round(s['mrl_full_median'],4), s['rmst100'], s['relapse_n'], s['relapse_den'])
