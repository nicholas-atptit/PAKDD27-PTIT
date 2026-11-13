"""Draw the held-out stratified evaluation sample from rejected (non-primary) in-scope disclosures.
Strata: market x {R+: routine detector fires; C+: ontology concept present, no routine detector; C-: neither}.
The blinded file shows no detector output."""
import sys, json; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from vdq import io, lexicon as lx, registry_qc as rq
SEED = 20261101; N = {"R+": 12, "C+": 20, "C-": 12}
pop = io.population()
rej = pop[pop.primary_shock_final != 'True'].copy()
def strat(h):
    d = rq.semantic_decision(h, '')
    if d.routine_type: return 'R+'
    return 'C+' if d.concepts else 'C-'
rej['stratum'] = rej.headline_or_description.map(strat)
counts = rej.groupby(['market', 'stratum']).size().rename('population_n').reset_index()
rng = np.random.default_rng(SEED); parts = []
for (m, s), g in rej.groupby(['market', 'stratum']):
    k = min(N[s], len(g)); parts.append(g.iloc[np.sort(rng.choice(len(g), size=k, replace=False))])
smp = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
smp.insert(0, 'eval_id', [f'H{i:03d}' for i in range(len(smp))])
smp[['eval_id','event_id_v9','market','stratum','ticker','event_date','event_category','semantic_status','headline_or_description']].to_csv('evidence/HELDOUT_SAMPLE_KEY.csv', index=False)
smp[['eval_id','market','ticker','event_date','headline_or_description']].to_csv('evidence/HELDOUT_SAMPLE_BLINDED.csv', index=False)
counts.merge(smp.groupby(['market','stratum']).size().rename('sample_n').reset_index()).to_csv('evidence/HELDOUT_STRATA.csv', index=False)
print(counts.merge(smp.groupby(['market','stratum']).size().rename('sample_n').reset_index()).to_string(index=False)); print(len(smp))
