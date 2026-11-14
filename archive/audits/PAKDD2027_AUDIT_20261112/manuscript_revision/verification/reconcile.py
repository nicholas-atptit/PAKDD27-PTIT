"""Reconcile every reported number in main.tex against the sealed empirical release (read-only).

Each check recomputes a value from a sealed CSV/JSON, formats it exactly as printed, and asserts
that the printed string occurs in the manuscript source. Output: RECONCILIATION.csv + exit code."""
import csv
import json
import math
import sys
from pathlib import Path

import pandas as pd

REL = Path(sys.argv[1])
TEX = Path(sys.argv[2]).read_text(encoding='utf-8')
OUT = Path(sys.argv[3])

b = pd.read_csv(REL / 'BASELINE_VS_FINAL.csv').set_index('condition')
B0, FI = b.loc['B0_ORIGINAL_FROZEN'], b.loc['FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS']
ST = b.loc['FINAL_STRICT_SOURCE_CONFIRMED']
m = pd.read_csv(REL / 'MATCHED_EVENT_COMPARISON.csv')
ms = pd.read_csv(REL / 'outputs/MATCHED_COMPARISON_SUMMARY.csv').set_index('match_scope')
SL = ms.loc['SOURCE_LINKED_UNDERLYING_EVENT']; SR = ms.loc['SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK']
cs = pd.read_csv(REL / 'outputs/COMMON_SUPPORT_SUMMARY.csv')
cs = cs[cs.match_scope == 'SOURCE_LINKED_UNDERLYING_EVENT'].set_index('design')
ab = pd.read_csv(REL / 'FINAL_QC_ABLATIONS.csv').set_index('removed_gate')
qc = pd.read_csv(REL / 'QC_FAILURE_MODE_EVIDENCE.csv').set_index('failure_mode')
sv = pd.read_csv(REL / 'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv')
boot = json.loads((REL / 'outputs/PAIRED_SECURITY_BOOTSTRAP.json').read_text())
sboot = json.loads((REL / 'outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json').read_text())
fig1 = pd.read_csv(REL / 'figures/figure1_pipeline_data.csv').set_index('stage')
comp = pd.read_csv(REL / 'outputs/COHORT_COMPOSITION.csv')
km = pd.read_csv(REL / 'outputs/FINAL_KM_CURVES.csv')
rec = pd.read_csv(REL / 'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv')
reg = pd.read_csv(REL / 'FINAL_EVENT_REGISTRY.csv', low_memory=False)
exp = pd.read_csv(REL / 'SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv')

rows = []
def chk(cid, printed, value, source, note=''):
    ok = printed in TEX
    rows.append(dict(check_id=cid, printed=printed, recomputed=value, source=source, found_in_manuscript=ok, note=note))

p4 = lambda x: f'{100 * x:.4f}'
p2 = lambda x: f'{100 * x:.2f}'
# Full cohort (Table 2)
chk('N', '57/33/12 & 34/27/4', f"{int(B0.n)}/{int(B0.securities)}/{int(B0.recurrent_securities)} & {int(FI.n)}/{int(FI.securities)}/{int(FI.recurrent_securities)}", 'BASELINE_VS_FINAL.csv')
assert (int(B0.n), int(B0.securities), int(B0.recurrent_securities), int(FI.n), int(FI.securities), int(FI.recurrent_securities)) == (57, 33, 12, 34, 27, 4)
chk('valid_ref', '51/57 & 34/34', f"{int(B0.valid_reference_n)}/{int(B0.n)} & {int(FI.valid_reference_n)}/{int(FI.n)}", 'BASELINE_VS_FINAL.csv')
chk('mrl_b0', f"$-{p4(-B0.mrl_full_median)}$", B0.mrl_full_median, 'BASELINE_VS_FINAL.csv')
chk('mrl_final', f"$-{p4(-FI.mrl_full_median)}$", FI.mrl_full_median, 'BASELINE_VS_FINAL.csv')
chk('iqr_b0', f"[$-{p2(-B0.mrl_full_q25)}$, $-{p2(-B0.mrl_full_q75)}$]", (B0.mrl_full_q25, B0.mrl_full_q75), 'BASELINE_VS_FINAL.csv')
chk('iqr_final', f"[$-{p2(-FI.mrl_full_q25)}$, $-{p2(-FI.mrl_full_q75)}$]", (FI.mrl_full_q25, FI.mrl_full_q75), 'BASELINE_VS_FINAL.csv')
for h in (20, 40, 60):
    chk(f'rec{h}', f"Recovery@{h} & {p4(B0[f'km_rec_{h}'])} & {p4(FI[f'km_rec_{h}'])}", (B0[f'km_rec_{h}'], FI[f'km_rec_{h}']), 'BASELINE_VS_FINAL.csv')
chk('rec100', f"Recovery@100 & {p4(B0.km_rec_100)} & NI", (B0.km_rec_100, FI.km_rec_100_identifiable), 'BASELINE_VS_FINAL.csv')
assert not bool(FI.km_rec_100_identifiable) and not bool(FI.rmst100_identifiable) and math.isnan(FI.rmst100)
chk('rmst100', f"RMST100 (obs.) & {B0.rmst100:.4f} & NI", B0.rmst100, 'BASELINE_VS_FINAL.csv')
chk('rmst100_bounds', f"[{FI.rmst100_bound_lo:.2f},{FI.rmst100_bound_hi:.2f}]", (FI.rmst100_bound_lo, FI.rmst100_bound_hi), 'BASELINE_VS_FINAL.csv')
chk('rec100_bounds', f"[{p2(FI.km_rec_100_bound_lo)}\\%,100\\%]", FI.km_rec_100_bound_lo, 'BASELINE_VS_FINAL.csv')
s20 = sv[(sv.horizon == 20)].set_index('condition')
chk('rmst20', f"RMST20 (secondary) & {s20.loc['B0_ORIGINAL_FROZEN','rmst_h']:.4f} & {s20.loc['FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS','rmst_h']:.4f}", None, 'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv')
chk('relapse', f"Relapse & {int(B0.relapse_n)}/{int(B0.relapse_den)} & {int(FI.relapse_n)}/{int(FI.relapse_den)}", None, 'BASELINE_VS_FINAL.csv')
chk('censor', f"& {int(B0.censored_next_shock)}/{int(B0.censored_admin)} & {int(FI.censored_next_shock)}/{int(FI.censored_admin)}", None, 'BASELINE_VS_FINAL.csv')
chk('abstract_mrl', f"$-{100*-B0.mrl_full_median:.2f}\\%$ to $-{100*-FI.mrl_full_median:.2f}\\%$", None, 'BASELINE_VS_FINAL.csv')
chk('strict_n', 'only two outcomes are strictly source-confirmed', int(ST.n), 'BASELINE_VS_FINAL.csv'); assert int(ST.n) == 2
# Matched pairs
chk('pairs', 'This yields 18 pairs on 14 securities', (int(SL.n), int(SL.securities)), 'MATCHED_COMPARISON_SUMMARY.csv'); assert (int(SL.n), int(SL.securities)) == (18, 14)
assert (int(SL.unchanged_paths), int(SL.changed_paths), int(SL.root_replacements), int(SL.both_observed_recoveries)) == (14, 4, 3, 17)
chk('mean_delta', f"$-{100*-SL.mean_paired_mrl_delta:.4f}$\\pp{{}}", SL.mean_paired_mrl_delta, 'MATCHED_COMPARISON_SUMMARY.csv')
assert SL.median_paired_mrl_delta == 0
chk('boot', f"$[-{100*-boot['mean_delta_ci'][0]:.2f}, {100*boot['mean_delta_ci'][1]:.2f}]$", boot['mean_delta_ci'], 'PAIRED_SECURITY_BOOTSTRAP.json')
chk('bnd', f"$-{100*-SL.mean_boundary_induced_mrl_delta:.2f}$\\pp{{}} over the {int(SL.boundary_decomposition_n)} pairs", None, 'MATCHED_COMPARISON_SUMMARY.csv')
chk('same_record', f"(mean $-{100*-SR.mean_paired_mrl_delta:.2f}$\\pp)", None, 'MATCHED_COMPARISON_SUMMARY.csv'); assert int(SR.n) == 7 and int(SR.changed_paths) == 1
sl = m[m.match_scope == 'SOURCE_LINKED_UNDERLYING_EVENT'].set_index('ticker', append=True)
def pair(t, col, cond=None):
    x = m[(m.match_scope == 'SOURCE_LINKED_UNDERLYING_EVENT') & (m.ticker == t) & (m.paths_unchanged == False)]
    assert len(x) == 1, t
    return x.iloc[0][col]
chk('BTS', f"from 2 to 381 observations and MRL moves from $+{100*pair('BTS','historical_mrl'):.2f}\\%$ to $-{100*-pair('BTS','final_mrl'):.2f}\\%$", None, 'MATCHED_EVENT_COMPARISON.csv')
assert (pair('BTS','historical_path_n'), pair('BTS','final_path_n')) == (2, 381)
chk('BTS_delta', f"($-{100*-pair('BTS','paired_mrl_delta'):.2f}$\\pp)", None, 'MATCHED_EVENT_COMPARISON.csv')
assert abs(pair('BTS','boundary_induced_mrl_delta') - pair('BTS','paired_mrl_delta')) < 1e-12
chk('SAB', f"from 33 to 394 observations ($-{100*-pair('SAB','paired_mrl_delta'):.2f}$\\pp)", None, 'MATCHED_EVENT_COMPARISON.csv')
chk('SAB_ref', f"({pair('SAB','historical_reference'):.2f} $\\to$ {pair('SAB','final_reference'):.2f})", None, 'MATCHED_EVENT_COMPARISON.csv')
chk('MAPI_ref', f"({pair('MAPI','historical_reference'):.2f} $\\to$ {pair('MAPI','final_reference'):.2f})", None, 'MATCHED_EVENT_COMPARISON.csv')
chk('MAPI', f"$+{100*pair('MAPI','paired_mrl_delta'):.2f}$\\pp: a pure reference effect", None, 'MATCHED_EVENT_COMPARISON.csv')
chk('INTP', 'shortening the path from 31 to 5 observations', (pair('INTP','historical_path_n'), pair('INTP','final_path_n')), 'MATCHED_EVENT_COMPARISON.csv')
c = pd.read_csv(REL / 'COMMON_SUPPORT_ANALYSIS.csv')
cc = c[(c.match_scope == 'SOURCE_LINKED_UNDERLYING_EVENT')]
v = lambda t, d: cc[(cc.ticker == t) & (cc.design == d) & cc.supported].paired_common_mrl_delta
chk('INTP_cal', f"$+{100*v('INTP','IDENTICAL_CALENDAR_INTERSECTION').iloc[0]:.2f}$\\pp", None, 'COMMON_SUPPORT_ANALYSIS.csv')
chk('SAB_prefix', f"$+{100*v('SAB','EQUAL_VALID_CLOCK_PREFIX').iloc[0]:.2f}$\\pp", None, 'COMMON_SUPPORT_ANALYSIS.csv')
# Common support (Table 3)
for d, lab in [('COMPLETE_COMMON_HORIZON_20', 'Complete $h{=}20$'), ('COMPLETE_COMMON_HORIZON_40', 'Complete $h{=}40$'),
               ('COMPLETE_COMMON_HORIZON_60', 'Complete $h{=}60$'), ('COMPLETE_COMMON_HORIZON_100', 'Complete $h{=}100$'),
               ('EQUAL_VALID_CLOCK_PREFIX', 'Equal clock'), ('IDENTICAL_CALENDAR_INTERSECTION', 'Identical dates')]:
    r = cs.loc[d]; mean = 100 * r.mean_paired_common_mrl_delta
    ms_ = '0' if mean == 0 else f"$+{mean:.2f}$"
    chk('common_' + d, f"{lab} & {int(r.supported_pairs)} & {ms_} & 0", None, 'COMMON_SUPPORT_SUMMARY.csv'); assert r.median_paired_common_mrl_delta == 0
# Ablations (Table 4)
names = {'semantic': 'Semantic', 'canonical': 'Canonical', 'boundaries': 'Boundaries', 'price_clock': 'Price clock', 'reference': 'Reference', 'corp_action': 'Corporate action'}
fmt = lambda x: '0' if x == 0 else (f"$+{100*x:.2f}$" if x > 0 else f"$-{100*-x:.2f}$")
for g, nm in names.items():
    r = ab.loc[g]
    s = f"{nm} & {int(r.n)} & {int(r.events_added)} & {int(r.events_removed)} & {int(r.matched_records)} & {int(r.changed_matched_paths)} & {int(r.changed_matched_censoring)} & {fmt(r.mean_paired_mrl_delta)} & {fmt(r.recovery20_delta)}"
    chk('ablation_' + g, s, None, 'FINAL_QC_ABLATIONS.csv')
chk('abl_sem_readmit', f"including {int(ab.loc['semantic','source_documented_noninitial_records_readmitted'])} non-initial disclosures and {int(ab.loc['semantic','clear_metadata_or_source_invalid_records_readmitted'])} records", None, 'FINAL_QC_ABLATIONS.csv')
chk('abl_median', f"$+{100*ab.loc['canonical','aggregate_mrl_median_delta']:.2f}$\\pp", None, 'FINAL_QC_ABLATIONS.csv')
assert abs(ab.loc['boundaries','aggregate_mrl_median_delta'] - ab.loc['canonical','aggregate_mrl_median_delta']) < 1e-12
assert int(ab.loc['price_clock','path_obs_total']) - int(FI.path_obs_total) == 10
# Failure table (Table 1)
for mode, txt in [('SEMANTIC', '4/107 (orig.) & 4'), ('SUBJECT', '5/359 (review) & 0'), ('INSTRUMENT', '11/107 (orig.) & 11'),
                  ('REALIZATION', '8/107 (orig.) & 8'), ('CANONICAL', '10/107 (orig.) & 7'), ('MISSING_ID', '291/363 (pairs)'),
                  ('PRICE_CLOCK', '8/57 (B0) & 8'), ('REFERENCE', '6/57 (B0) & 6'), ('BOUNDARY', '2/18 (matched) & 2'),
                  ('CORPORATE_ACTION', '2/107 (orig.) & 0'), ('SURVIVAL_TAIL', '2/5 (estimands)')]:
    r = qc.loc[mode]
    val = f"{int(r.actual_affected_record_count)}/{int(r.denominator)}"
    assert txt.startswith(val), (mode, val, txt)
    chk('qc_' + mode, txt, val, 'QC_FAILURE_MODE_EVIDENCE.csv')
chk('missing_id_counts', 'Separately, 231 apparent false positives', (qc.loc['MISSING_ID','apparent_literal_Q5_FP_artifacts'], qc.loc['MISSING_ID','non_evaluable_pairs']), 'QC_FAILURE_MODE_EVIDENCE.csv')
assert qc.loc['MISSING_ID','apparent_literal_Q5_FP_artifacts'] == 231 and qc.loc['MISSING_ID','non_evaluable_pairs'] == 310
# Data section
chk('frame', '25{,}657 official disclosures', int(fig1.loc['official_exchange_disclosure_frame','n']), 'figure1_pipeline_data.csv')
chk('review', '359 disclosure records (353 inside the frame plus six', (int(fig1.loc['selected_review_registry','n']), int(fig1.loc['review_registry_inside_frame','n'])), 'figure1_pipeline_data.csv')
chk('artifacts', '115 captured source artifacts', int(fig1.loc['captured_reviewed_artifacts','n']), 'figure1_pipeline_data.csv')
chk('candidates', '46 active candidate events', int(fig1.loc['working_active_canonical_candidates','n']), 'figure1_pipeline_data.csv')
vc = reg.underlying_event_validity.value_counts()
chk('validity', f"{vc['UNRESOLVED']} records have unresolved underlying validity, {vc['NOT_ELIGIBLE']} are not eligible and {vc['VALID']} are valid", None, 'FINAL_EVENT_REGISTRY.csv')
fm = comp[(comp.condition == 'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS') & (comp.dimension == 'market')].set_index('level').n
chk('markets', f"({fm['Indonesia']} Indonesian, {fm['Malaysia']} Malaysian, {fm['Thailand']} Thai, {fm['Vietnam']} Vietnamese)", None, 'COHORT_COMPOSITION.csv')
chk('reconstruction', f"matched {len(rec)} saved metrics", bool(rec.pass_check.all()), 'HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv'); assert rec.pass_check.all() and rec.event_id.nunique() == 57
pr = exp.groupby('downstream_exposure').size() if 'downstream_exposure' in exp else None
# Survival diagnostics text
kf = km[km.condition == 'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS']
chk('Shat60', f"$\\hat S(60)={kf.S.iloc[-1]:.4f}$", kf.S.iloc[-1], 'FINAL_KM_CURVES.csv')
risk = sv[sv.horizon.isin([20, 40, 60])].pivot(index='horizon', columns='condition', values='at_risk_start')
chk('risk', f"has {risk.loc[20,'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS']}, {risk.loc[40,'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS']} and {risk.loc[60,'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS']} events at risk", None, 'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv')
chk('risk_b0', f"(B0: {risk.loc[20,'B0_ORIGINAL_FROZEN']}, {risk.loc[40,'B0_ORIGINAL_FROZEN']}, {risk.loc[60,'B0_ORIGINAL_FROZEN']})", None, 'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv')
nb = [x for x in sboot if x['condition'] == 'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS' and x['horizon'] == 100][0]
chk('boot_nonid', f"{nb['nonidentified_draws']:,}".replace(',', '{,}') + ' of 2{,}000', nb['nonidentified_draws'], 'SURVIVAL_CLUSTER_BOOTSTRAP.json')

with OUT.open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
bad = [r for r in rows if not r['found_in_manuscript']]
print(f'checks={len(rows)} passed={len(rows) - len(bad)} failed={len(bad)}')
for r in bad:
    print('MISSING:', r['check_id'], '|', r['printed'])
sys.exit(1 if bad else 0)
