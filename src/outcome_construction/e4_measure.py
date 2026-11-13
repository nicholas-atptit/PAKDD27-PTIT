"""Recompute observations, references and boundaries from the permitted panel."""
from common import *
from vdq import estimands as es
from vdq.price_qc import CLOCK_CLASSES
from e4_registry import select_members

def boundaries(ev,keep,strictly_later=True):
    result={}
    for _,g in ev[keep].groupby('security_id'):
        g=g.sort_values(['effective_session','event_timestamp','event_id'])
        for i,r in enumerate(g.itertuples()):
            candidates=g[g.effective_session>r.effective_session] if strictly_later else g.iloc[i+1:]
            result[r.event_id]=(candidates.effective_session.iloc[0],';'.join(candidates[candidates.effective_session==candidates.effective_session.iloc[0]].event_id)) if len(candidates) else (pd.NaT,'')
    return result

def original_timeline_boundary(ev,r):
    if r['original_registry_member']:
        return (pd.to_datetime(r['frozen_next_session']) if r['frozen_next_session'] else pd.NaT,'SAVED_ORIGINAL_BOUNDARY')
    # No frozen record exists for a newly sourced root. Define the ablation against
    # the old registry timeline, rather than silently treating it as uncensored.
    later=ev[ev.original_registry_member & ev.security_id.eq(r['security_id']) & (ev.effective_session>r['effective_session'])].sort_values(['effective_session','event_id'])
    return (later.effective_session.iloc[0],';'.join(later[later.effective_session==later.effective_session.iloc[0]].event_id)) if len(later) else (pd.NaT,'ORIGINAL_REGISTRY_HAS_NO_LATER_EVENT')

def measure(ctx,ev,scenario='MAIN',omit=None):
    keep=select_members(ev,scenario,semantic=omit!='semantic',canonical=omit!='canonical')
    b=boundaries(ev,keep,scenario!='SEQUENTIAL_SAME_SESSION_BOUNDARY');groups=dict(tuple(ctx.prices.groupby('security_id')))
    condition_roots={}
    for _,g in ev[keep].groupby('underlying_event_id'):
        root=g.sort_values(['event_timestamp','event_id']).event_id.iloc[0]
        for eid in g.event_id:condition_roots[eid]=eid if omit=='canonical' else root
    rows=[];outs=[];paths=[]
    for r in ev.to_dict('records'):
        eid=r['event_id'];active=bool(keep.loc[ev.index[ev.event_id==eid][0]])
        reason='' if active else ('NONCANONICAL_DISCLOSURE' if r['source_qualifying_record'] and r['group_role']!='CANONICAL' else r['reason_code'])
        boundary,bid=b.get(eid,(pd.NaT,''))
        if omit=='boundaries':boundary,bid=original_timeline_boundary(ev,r)
        row=dict(event_id=eid,active=active,boundary=boundary,boundary_event_id=bid,path_len=0,reference_price=np.nan,reference_date=pd.NaT,
                 reference_class='',reference_staleness_sessions=np.nan,discontinuity_date=pd.NaT,a_i=0,n_i=np.nan)
        row['condition_canonical_event_id']=condition_roots.get(eid,'')
        row['condition_group_role']='CANONICAL_UNDER_CONDITION' if active and condition_roots.get(eid)==eid else 'INACTIVE_OR_ATTACHED_DISCLOSURE'
        g=groups.get(r['security_id']);eff=r['effective_session']
        rights=r['frozen_rights_event'] if omit=='semantic' else r['rights_event']
        if active and rights:reason='ISSUER_RIGHTS_ECONOMIC_ADJUSTMENT_UNVALIDATED'
        if active and r['event_instrument'].startswith('STAPLED_SECURITY'):reason='STAPLED_SECURITY_PRICE_EXPOSURE_MAPPING_UNRESOLVED'
        if g is None:
            if active and not reason:reason='NO_PERMITTED_PRICE_SERIES'
        else:
            allowed=CLOCK_CLASSES | ({'CORPORATE_ACTION_UNRESOLVED'} if omit=='corp_action' else set())
            series=g if omit=='price_clock' else g[g.validity_class.isin(allowed)]
            pre=series[series.date<eff];post=series[series.date>eff]
            if len(pre):
                ref=pre.iloc[-1];stale=ctx.session_pos[r['market']][eff]-ctx.session_pos[r['market']][ref.date]
                row.update(reference_date=ref.date,reference_price=float(ref.analysis_close),reference_class=ref.validity_class,reference_staleness_sessions=stale)
                if active and not reason and omit!='reference':
                    if ref.validity_class not in CLOCK_CLASSES:reason='REFERENCE_NOT_VALID_TRADED_OBSERVATION'
                    elif stale>ctx.params['reference_max_staleness_sessions']:reason='REFERENCE_STALENESS_EXCEEDS_CEILING'
            elif active and not reason:reason='NO_VALID_PRE_EVENT_REFERENCE'
            path=post[post.date<boundary] if pd.notna(boundary) else post
            row.update(a_i=len(post),n_i=len(path) if pd.notna(boundary) else np.nan)
            discontinuity=False
            if omit!='corp_action':
                ca=g[(g.date>eff)&g.validity_class.eq('CORPORATE_ACTION_UNRESOLVED')]
                if pd.notna(boundary):ca=ca[ca.date<boundary]
                if len(ca):
                    cut=ca.date.iloc[0];row['discontinuity_date']=cut;discontinuity=True;path=path[path.date<cut]
            row['path_len']=len(path)
            if active and not reason and path.empty:reason='ZERO_RETAINED_VALID_CLOCK'
            if active and not reason:
                out=es.path_outcome(path.analysis_close.to_numpy(float),row['reference_price'],ctx.params['relapse_window'],ctx.params['relapse_threshold'])
                if out['recovered']:censor=''
                elif discontinuity:censor='PRICE_DISCONTINUITY'
                elif pd.notna(boundary) and len(post) and boundary<=post.date.max():censor='NEXT_PRIMARY_SHOCK'
                else:censor='ADMINISTRATIVE_END'
                out.update(event_id=eid,security_id=r['security_id'],market=r['market'],ticker=r['ticker'],family=r['corrected_family'],censor=censor,
                           first_date=path.date.iloc[0],last_date=path.date.iloc[-1],reference_price=row['reference_price'],reference_date=row['reference_date'],
                           effective_session=eff,boundary=boundary,boundary_event_id=bid,analysis_episode_id=r['analysis_episode_id'],
                           evidence_tier=r['evidence_tier'],underlying_event_id=r['underlying_event_id'])
                for h in es.H:
                    out[f'mrl_{h}_full_horizon']=out[f'mrl_{h}'] if len(path)>=h else np.nan;out[f'mrl_{h}_complete_support']=len(path)>=h
                outs.append(out)
                for j,p in enumerate(path.itertuples(),1):paths.append(dict(event_id=eid,security_id=r['security_id'],date=p.date,clock_index=j,analysis_close=p.analysis_close,validity_class=p.validity_class,reference_price=row['reference_price'],effective_session=eff,boundary=boundary))
        row.update(outcome_eligible=active and not reason,exclusion_reason=reason)
        rows.append(row)
    cohort=ev.merge(pd.DataFrame(rows),on='event_id',validate='one_to_one');outcomes=pd.DataFrame(outs)
    summary=es.summarize(outcomes) if len(outcomes) else {'n':0,'securities':0}
    summary['active_underlying_n']=int(keep.sum());summary['unique_analysis_episodes']=int(outcomes.analysis_episode_id.nunique()) if len(outcomes) else 0
    for h in es.H:
        summary[f'mrl_{h}_full_horizon_n']=int(outcomes[f'mrl_{h}_complete_support'].sum()) if len(outcomes) else 0
        summary[f'mrl_{h}_full_horizon_median']=outcomes[f'mrl_{h}_full_horizon'].median() if len(outcomes) else np.nan
    return dict(cohort=cohort,outcomes=outcomes,paths=pd.DataFrame(paths),summary=summary)
