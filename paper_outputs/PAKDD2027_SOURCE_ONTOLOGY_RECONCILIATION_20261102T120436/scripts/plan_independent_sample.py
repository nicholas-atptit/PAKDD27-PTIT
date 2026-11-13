"""Planning calculations only; no sample drawn and no new scientific labels."""
import sys
sys.dont_write_bytecode=True
from common import *
from scipy.stats import hypergeom
import math


def zero_hit_sample_size(N,threshold=0.01,alpha=0.05/12):
    """Smallest n rejecting K>=ceil(threshold*N) after zero decisive hits, SRSWOR."""
    if N<=0:return 0,0,1.0
    K=max(1,math.ceil(threshold*N))
    lo,hi=0,N
    while lo<hi:
        n=(lo+hi)//2
        if hypergeom.pmf(0,N,K,n)<=alpha:hi=n
        else:lo=n+1
    return lo,K,float(hypergeom.pmf(0,N,K,lo))


def main():
    original=read(HIST/'evidence/HELDOUT_STRATA.csv')
    save(original,'inputs/ORIGINAL_HELDOUT_STRATA.csv')
    save(read(HIST/'evidence/HELDOUT_SAMPLE_KEY.csv'),'inputs/ORIGINAL_HELDOUT_SAMPLE_KEY.csv')
    rows=[]
    for r in original.itertuples():
        N,n=int(r.population_n),int(r.sample_n)
        remaining=N-n
        fresh,K,p=zero_hit_sample_size(remaining)
        rows.append({'market':r.market,'stratum':r.stratum,'original_N_h':N,'original_n_h':n,
                     'original_inclusion_probability':n/N,'original_weight':N/n,'remaining_N_h':remaining,
                     'planned_new_document_n_h':fresh,'new_conditional_inclusion_probability':fresh/remaining,
                     'new_conditional_weight':remaining/fresh,'target_remainder_rate':0.01,'K_at_threshold':K,
                     'alpha_h':0.05/len(original),'zero_hit_probability_at_threshold':p,
                     'interpretation':'Conditional zero-decisive-hit planning only. Unknown/inaccessible is not zero. No sample drawn.'})
    d=pd.DataFrame(rows)
    save(d,'outputs/INDEPENDENT_REJECTED_SAMPLE_PLAN.csv')
    # Exact lower binomial bound when every independently sampled gold-positive
    # event is correctly detected. This is power/precision planning, not evidence.
    n90=math.ceil(math.log(0.05)/math.log(.90))
    n90market=math.ceil(math.log(0.05/4)/math.log(.90))
    summary={'original_probability_sample_n':int(d.original_n_h.sum()),'original_rejected_population_N':int(d.original_N_h.sum()),
             'new_remainder_document_sample_n':int(d.planned_new_document_n_h.sum()),'remaining_population_N':int(d.remaining_N_h.sum()),
             'new_draw_executed':False,'new_labels_created':False,
             'one_sided_95_lower_recall_at_all_correct_n29':0.05**(1/n90),
             'independent_gold_positive_clusters_for_90pct_lower_bound_if_all_correct_pooled':n90,
             'independent_gold_positive_clusters_per_market_bonferroni_if_all_correct':n90market,
             'initial_fresh_cluster_classification_QA_target':400,'minimum_fresh_cluster_classification_QA':300,
             'class_specific_worst_case_95_halfwidth_0_10_approx_n':math.ceil(1.96**2*.25/.1**2),
             'stop_rule':'If new independent positive event clusters are insufficient, recall remains NOT_IDENTIFIED. Do not pad with updates or development cases.'}
    (ROOT/'outputs/INDEPENDENT_SAMPLE_PLAN_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary))


if __name__=='__main__':main()
