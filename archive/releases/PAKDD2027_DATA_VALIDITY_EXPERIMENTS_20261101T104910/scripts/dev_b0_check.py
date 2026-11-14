import sys, json, time; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from vdq import io, price_qc, pipeline as pl
t0 = time.time()
params = json.load(open('config/qc_params_v1.json'))
pr = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
print('classified', len(pr), round(time.time()-t0, 1), 's'); print(pr.validity_class.value_counts().to_dict())
ctx = pl.build_context(params, pr)
ev = ctx.events
tm = ev[ev.frozen_technical_main]
print('QC5 effective-session mismatches vs frozen:', int((tm.effective_session.dt.strftime('%Y-%m-%d') != tm.frozen_effective_session).sum()))
b0 = pl.run(ctx, pl.CONDITIONS['B0_ORIGINAL_FROZEN'])
o = b0['outcomes'].set_index('event_id'); fz = io.frozen()['frozen_event_outcomes'].set_index('event_id')
print('B0 n', len(o), 'ids equal', set(o.index) == set(fz.index))
chk = {'mrl_full': 'maximum_reference_relative_loss_full', 'duration': 'observed_duration_full', 't_bottom': 'time_to_first_bottom_valid_observation', 'c_full': 'c_i_full'}
for a, b in chk.items(): print(a, int((~np.isclose(o[a].astype(float), fz.loc[o.index, b].astype(float))).sum()))
print('relapse', int((o.relapse != fz.loc[o.index, 'relapsed_within_20_below_95pct'].map(io.truthy)).sum()), 'censor', int((o.censor != fz.loc[o.index,'censor_reason_full'].replace('RECOVERED_BEFORE_CENSOR_BOUNDARY','')).sum()))
el = io.frozen()['frozen_outcome_eligible_main'].set_index('event_id')
print('overlap_100 mismatches', int((o.overlap_100 != el.loc[o.index, 'overlap_100'].map(io.truthy)).sum()))
s = b0['summary']; print({k: s[k] for k in ['n','recoveries','km_rec_100','mrl_full_median','rmst100','relapse_n','relapse_den']})
print(b0['cohort'].exclusion_reason.value_counts().to_dict())
