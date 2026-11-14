"""Independent reconstruction of the reported QC4 pair result; no QC-rule changes."""
import sys
sys.dont_write_bytecode=True
from common import *
import itertools


def main():
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    zi=z.set_index('packet_id')
    edges=[]
    for r in z.to_dict('records'):
        for target in sorted(links(r[q(5)])):
            assert target in zi.index and target!=r['packet_id']
            s=zi.loc[target]
            assert (r['market'],r['ticker'])==(s.market,s.ticker)
            edges.append((r['packet_id'],target))
    component=graph(list(z.packet_id),edges)
    assert all(component[r.packet_id]==r.human_group for r in z.itertuples())
    direct=set(edges)
    eframe=pd.DataFrame([{'packet_id_a':a,'packet_id_b':b,'reciprocal':(b,a) in direct,
                         'same_population_record':zi.loc[a,'event_id']==zi.loc[b,'event_id'],
                         'component':component[a]} for a,b in edges])
    save(eframe,'outputs/Q5_DIRECTED_LINK_RECONSTRUCTION.csv')
    save(z[['packet_id','event_id','market','ticker','human_group',q(5)]],'outputs/Q5_GRAPH_COMPONENTS.csv')
    reg=z[z.set.eq('REGISTRY_107')]
    old=read(CLOSE/'outputs/CORRECTED_EVENT_REGISTRY.csv').set_index('original_event_id')
    pairs=[]
    for sid,g in reg.groupby('security_id'):
        for a,b in itertools.combinations(list(g.itertuples()),2):
            ca,cb=old.loc[a.event_id,'corrected_canonical_id'],old.loc[b.event_id,'corrected_canonical_id']
            hu=component[a.packet_id]==component[b.packet_id]
            relation=actual_canonical_relation(ca,cb)
            pairs.append({'security_id':sid,'packet_id_a':a.packet_id,'packet_id_b':b.packet_id,'event_id_a':a.event_id,'event_id_b':b.event_id,
                          'ticker':a.ticker,'title_a':a.official_title_verbatim,'title_b':b.official_title_verbatim,
                          'machine_canonical_a':ca,'machine_canonical_b':cb,'naive_predicted_same':ca==cb,
                          'proper_machine_relation':relation,'q5_linked_after_closure':hu,'q5_direct_link':(a.packet_id,b.packet_id) in direct or (b.packet_id,a.packet_id) in direct,
                          'literal_reference_relation':'SAME' if hu else 'NOT_LINKED_NOT_EXPLICITLY_ADJUDICATED_DISTINCT',
                          'case_identifiers_a':';'.join(sorted(set(re.findall(r'Sor\s*Wor\.?\s*(\d+/\d+)',a.official_title_verbatim,re.I)))),
                          'case_identifiers_b':';'.join(sorted(set(re.findall(r'Sor\s*Wor\.?\s*(\d+/\d+)',b.official_title_verbatim,re.I))))})
    d=pd.DataFrame(pairs)
    def counts(g,predcol):
        pred=g[predcol] if predcol=='naive_predicted_same' else g.proper_machine_relation.eq('SAME')
        ref=g.q5_linked_after_closure
        return {'TP':int((pred&ref).sum()),'FP':int((pred&~ref).sum()),'FN':int((~pred&ref).sum()),'TN':int((~pred&~ref).sum())}
    naive=counts(d,'naive_predicted_same')
    applicable=d[d.proper_machine_relation.ne('NOT_APPLICABLE_CANONICAL_ID_MISSING')]
    literal=counts(applicable,'proper')
    assert naive=={'TP':76,'FP':232,'FN':2,'TN':53}
    both_missing=d.machine_canonical_a.eq('')&d.machine_canonical_b.eq('')
    phantom_fp=int((both_missing&~d.q5_linked_after_closure).sum())
    phantom_tp=int((both_missing&d.q5_linked_after_closure).sum())
    save(d,'outputs/QC4_ALL_SAME_SECURITY_PAIRS.csv')
    save(applicable[applicable.proper_machine_relation.eq('SAME')!=applicable.q5_linked_after_closure],'outputs/QC4_NONMISSING_PAIR_DISCREPANCIES.csv')
    sumrows=[{'scope':'ORIGINAL_NAIVE_MISSING_ID_COMPARISON','pairs':len(d),**naive,'reference_status':'INVALID_PREDICTION_CONSTRUCTION'},
             {'scope':'NONMISSING_CANONICAL_IDS_LITERAL_Q5_REFERENCE','pairs':len(applicable),**literal,'reference_status':'DESCRIPTIVE_PAIR_DISAGREEMENT_NOT_FINAL_CLUSTER_ACCURACY'}]
    save(pd.DataFrame(sumrows),'outputs/QC4_PAIR_RECONCILIATION_SUMMARY.csv')
    summary={'registry_pairs':len(d),'prior_naive_counts':naive,'both_missing_canonical_pairs':int(both_missing.sum()),
             'phantom_false_positives_from_blank_equality':phantom_fp,'phantom_true_positives_from_blank_equality':phantom_tp,
             'nonmissing_pair_counts':literal,'nonmissing_pair_n':len(applicable),'directed_links':len(edges),
             'unreciprocated_directed_links':int((~eframe.reciprocal).sum()),'self_links':0,'cross_security_links':0,
             'packet_components':len(set(component.values())),'packet_rows':len(z),'unique_population_records':z.event_id.nunique(),
             'closed_world_precision_is_final_accuracy':False,'rules_changed':False,'downstream_rerun':False}
    (ROOT/'outputs/DUPLICATE_GRAPH_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary))

if __name__=='__main__':main()
