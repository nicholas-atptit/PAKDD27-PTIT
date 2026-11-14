"""Six standalone scientific figures with exact exported data and deterministic metadata."""
from common import *
from final_analysis import FINAL,B0,MAIN
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
from matplotlib.ticker import MaxNLocator
from datetime import datetime,timezone
import textwrap

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'PAKDD_EMPIRICAL_FINAL_V1','pdf.fonttype':42,'savefig.facecolor':'white'})
BLUE='#2166ac';ORANGE='#b35806';GRAY='#666666';FIXED=datetime(2026,11,3,tzinfo=timezone.utc)
FILES=[]

def export(fig,name,data):
    data.to_csv(ROOT/'figures'/(name+'_data.csv'),index=False,encoding='utf-8-sig')
    for suffix in ['png','pdf','svg']:
        path=ROOT/'figures'/(name+'.'+suffix)
        metadata={'Creator':'PAKDD empirical analysis','CreationDate':FIXED,'ModDate':FIXED} if suffix=='pdf' else {'Date':FIXED.isoformat(),'Creator':'PAKDD empirical analysis'} if suffix=='svg' else {'Software':'PAKDD empirical analysis'}
        fig.savefig(path,dpi=220,bbox_inches='tight',metadata=metadata)
        FILES.append(dict(figure=name,path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size,data_path='figures/'+name+'_data.csv',data_sha256=sha(ROOT/'figures'/(name+'_data.csv'))))
    plt.close(fig)

def main():
    ev=read(ROOT/'FINAL_EVENT_REGISTRY.csv');timeline=read(ROOT/'FINAL_EVENT_TIMELINE.csv');out=read(ROOT/'FINAL_EVENT_LEVEL_OUTCOMES.csv');out=out[out.condition==FINAL];docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    active=timeline[timeline.active.map(truth)];inside=ev.sampling_frame_membership.eq('ORIGINAL_EXCHANGE_DISCLOSURE_FRAME').sum();outside=len(ev)-inside
    from vdq import io
    counts=pd.DataFrame([dict(stage='official_exchange_disclosure_frame',n=len(io.population()),unit='disclosures'),dict(stage='selected_review_registry',n=len(ev),unit='disclosures'),dict(stage='review_registry_inside_frame',n=int(inside),unit='disclosures'),dict(stage='additional_primary_records_outside_frame',n=int(outside),unit='disclosures'),dict(stage='captured_reviewed_artifacts',n=len(docs),unit='source_artifacts'),dict(stage='working_active_canonical_candidates',n=len(active),unit='candidate_event_ids'),dict(stage='eligible_outcomes',n=len(out),unit='outcomes'),dict(stage='contributing_securities',n=out.security_id.nunique(),unit='securities')])
    fig,ax=plt.subplots(figsize=(11,5));ax.set(xlim=(0,11),ylim=(0,5));ax.axis('off')
    boxes=[(0.1,2.9,2.4,1.1,f'Official exchange frame\n{len(io.population()):,} disclosures'),(3.1,2.9,3,1.1,f'Selected five-axis registry\n{len(ev)} disclosure records\n{inside} in frame + {outside} outside'),(7,2.9,3.5,1.1,f'Working canonical candidates\n{len(active)} active candidate IDs\nuncertainty status preserved'),(7,0.8,3.5,1.1,f'Eligible measured outcomes\n{len(out)} outcomes / {out.security_id.nunique()} securities'),(3.1,0.8,3,1.1,f'Captured source evidence\n{len(docs)} reviewed artifacts\nOriginals, contexts and copy\ncarry distinct provenance')]
    for x,y,w,h,label in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06',facecolor='#eef3f7',edgecolor=BLUE));ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=10)
    for a,b in [((2.55,3.45),(3,3.45)),((6.15,3.45),(6.9,3.45)),((8.75,2.8),(8.75,2)),((4.6,2),(4.6,2.8))]:ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,color=GRAY))
    ax.text(7.05,2.25,'Valid reference\nValid clock / CA\nCensoring',ha='left',fontsize=8)
    ax.set_title('Disclosure → event candidate → observed outcome',loc='left',weight='bold',pad=18)
    fig.text(.08,.02,'Counts describe the selected failure-analysis workflow. The registry is not a fully adjudicated census; arrows do not imply population coverage.',fontsize=9)
    export(fig,'figure1_pipeline',counts)

    taxonomy=read(ROOT/'QC_FAILURE_MODE_EVIDENCE.csv');fig,ax=plt.subplots(figsize=(12,6.8));ax.axis('off')
    cells=[]
    for r in taxonomy.itertuples():cells.append([r.failure_mode.replace('CORPORATE_ACTION','CORP_ACTION'),textwrap.fill(r.label,34),r.actual_affected_record_count+' / '+r.denominator,textwrap.fill(r.unit,29), 'Control behavior' if r.failure_mode=='SUBJECT' else 'Assumption-qualified' if 'ASSUMPTION' in r.evidence_status else 'Observed mechanism'])
    table=ax.table(cellText=cells,colLabels=['Mode','Observed failure/control issue','Affected /\ndenominator','Unit','Evidence scope'],cellLoc='left',colWidths=[.12,.29,.14,.27,.18],loc='center');table.auto_set_font_size(False);table.set_fontsize(8);table.scale(1,2.6)
    for (row,col),cell in table.get_celld().items():
        cell.set_edgecolor('#dddddd')
        if row==0:cell.set_facecolor('#e7eef5');cell.set_text_props(weight='bold')
    ax.set_title('Observed failure taxonomy with explicit denominators',loc='left',weight='bold',pad=18)
    fig.text(.04,.02,'Units differ across rows: counts must not be added or treated as a common error rate. Full source, root-cause and limitation fields are in QC_FAILURE_MODE_EVIDENCE.csv.',fontsize=8)
    export(fig,'figure2_failure_taxonomy',taxonomy)

    composition=read(ROOT/'outputs/COHORT_COMPOSITION.csv');composition['n']=composition.n.astype(int)
    crosswalk={'FORMAL_MERGER_OR_TAKEOVER':'M&A / CONTROL','M_AND_A':'M&A / CONTROL','M&A_CONTROL':'M&A / CONTROL','CREDIT_EVENT':'CREDIT / DISTRESS','DEFAULT_DISTRESS':'CREDIT / DISTRESS','CREDIT_RATING':'CREDIT / DISTRESS','LEGAL_LITIGATION':'LEGAL / REGULATORY','REGULATORY':'LEGAL / REGULATORY','REGULATORY_LEGAL':'LEGAL / REGULATORY','REGULATORY_SANCTION_OR_PENALTY':'LEGAL / REGULATORY','CAPITAL_ACTION':'CAPITAL ACTION','CAPITAL_REDUCTION':'CAPITAL ACTION','RIGHTS_OFFERING':'CAPITAL ACTION','STOCK_DISTRIBUTION':'CAPITAL ACTION','SUSPENSION_LISTING':'TRADING STATUS','PLANT_FIRE_OR_EXPLOSION':'OPERATING DISRUPTION'}
    fam=composition[composition.dimension=='family'].copy();fam['level']=fam.level.map(lambda v:crosswalk.get(v,v));fam=fam.groupby(['condition','level','denominator'],as_index=False).n.sum();fam['dimension']='harmonized_family';composition=pd.concat([composition,fam],ignore_index=True)
    save(pd.DataFrame([dict(original_family=k,display_family=v,basis='Display harmonization only; applied to both arms; no event reclassification') for k,v in crosswalk.items()]),'outputs/FAMILY_DISPLAY_CROSSWALK.csv')
    fig,axes=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[1.45,1]})
    for ax,dimension in zip(axes,['harmonized_family','market']):
        z=composition[composition.dimension==dimension].pivot(index='level',columns='condition',values='n').fillna(0).sort_index();y=np.arange(len(z));ax.barh(y-.18,z[B0],height=.35,label='B0',color=BLUE);ax.barh(y+.18,z[FINAL],height=.35,label='Final',color=ORANGE);ax.set_yticks(y,z.index,fontsize=8);ax.set_xlabel('Outcome count');ax.set_title('Harmonized display families' if dimension=='harmonized_family' else 'Market');ax.invert_yaxis();ax.xaxis.get_major_locator().set_params(integer=True)
    axes[0].legend(frameon=False);fig.suptitle('Before/after outcome composition: different cohorts',x=.03,ha='left',weight='bold');fig.tight_layout(rect=[0,.05,1,.94]);fig.text(.03,.02,'Composition changes can drive aggregate differences; this figure is not a paired effect or an accuracy comparison.',fontsize=9)
    export(fig,'figure3_cohort_composition',composition)

    matched=read(ROOT/'MATCHED_EVENT_COMPARISON.csv');matched=matched[(matched.membership=='MATCHED')&matched.match_scope.eq('SOURCE_LINKED_UNDERLYING_EVENT')].copy();matched['paired_mrl_delta']=matched.paired_mrl_delta.astype(float);matched=matched.sort_values(['paired_mrl_delta','underlying_event_id'])
    common=read(ROOT/'COMMON_SUPPORT_ANALYSIS.csv');common=common[common.design.eq('IDENTICAL_CALENDAR_INTERSECTION')&common.match_scope.eq('SOURCE_LINKED_UNDERLYING_EVENT')].set_index('underlying_event_id')
    fig,axes=plt.subplots(1,2,figsize=(12,7.3),sharey=True);y=np.arange(len(matched));colors=[ORANGE if truth(v) else BLUE for v in matched.root_replaced]
    axes[0].scatter(matched.paired_mrl_delta*100,y,c=colors,s=38,zorder=3);axes[0].set_title('Full retained-path paired change')
    supported=0
    for k,r in enumerate(matched.itertuples()):
        c=common.loc[r.underlying_event_id]
        if truth(c.supported):axes[1].scatter(float(c.paired_common_mrl_delta)*100,k,color=colors[k],s=38);supported+=1
        else:axes[1].text(.02,k,'No calendar overlap',va='center',fontsize=8,transform=axes[1].get_yaxis_transform())
    axes[1].set_title(f'Identical calendar dates ({supported} supported pairs)');axes[0].set_yticks(y,[r.ticker+' / '+r.underlying_event_id[-6:] for r in matched.itertuples()],fontsize=8)
    for ax in axes:ax.axvline(0,color='#999999',lw=.8);ax.grid(axis='x',alpha=.2);ax.set_xlabel('Final − B0 MRL (percentage points)')
    fig.suptitle(f'Source-linked underlying events: {len(matched)} pairs',x=.03,ha='left',weight='bold');fig.tight_layout(rect=[0,.06,1,.94]);fig.text(.03,.015,'Orange = replaced disclosure root. Own pre-event anchors are retained. Identity is source-linked; uncertain membership and event-unit assumptions remain explicit. No significance claim.',fontsize=8)
    export(fig,'figure4_matched_impact',matched.reset_index(drop=True))

    ab=read(ROOT/'FINAL_QC_ABLATIONS.csv').sort_values('removed_gate');fig,axes=plt.subplots(1,3,figsize=(12.5,5),sharey=True);y=np.arange(len(ab))
    for ax,column,title,color in [(axes[0],'n','Outcome count after gate removal',BLUE),(axes[1],'changed_matched_paths','Changed common-record paths',ORANGE),(axes[2],'mean_paired_mrl_delta','Mean paired MRL change',GRAY)]:
        values=ab[column].astype(float)*(100 if column.endswith('delta') else 1);ax.barh(y,values,height=.55,color=color);ax.axvline(0,color='#999999',lw=.7);ax.set_title(title,fontsize=10);ax.grid(axis='x',alpha=.15)
        for yy,v in zip(y,values):ax.annotate(f'{v:.3g}',(v,yy),xytext=(3 if v>=0 else -3,0),textcoords='offset points',va='center',ha='left' if v>=0 else 'right',fontsize=8)
        ax.margins(x=.2)
        if not column.endswith('delta'):ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    axes[0].set_yticks(y,ab.removed_gate);axes[0].axvline(len(out),color='black',ls='--',lw=.8);axes[2].set_xlabel('Percentage points; paired denominator varies')
    fig.suptitle('Executed one-gate-removal contrasts: effects interact',x=.03,ha='left',weight='bold');fig.tight_layout(rect=[0,.08,1,.94]);fig.text(.03,.02,'Counts are not detection accuracy. New intake is held fixed for semantic ablation. Root replacement and boundaries interact; contributions must not be summed.',fontsize=8)
    export(fig,'figure5_qc_ablations',ab)

    curves=read(ROOT/'outputs/FINAL_KM_CURVES.csv');support=read(ROOT/'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv');fig=plt.figure(figsize=(10,7.3));gs=fig.add_gridspec(2,1,height_ratios=[3.2,1.2]);ax=fig.add_subplot(gs[0]);tableax=fig.add_subplot(gs[1]);tableax.axis('off')
    for name,color,label in [(B0,BLUE,'B0'),(FINAL,ORANGE,'Final')]:
        c=curves[curves.condition==name].copy();t=c.time.astype(float).to_numpy();v=1-c.S.astype(float).to_numpy();ax.step(np.r_[0,t],np.r_[0,v],where='post',color=color,label=label,lw=1.8)
        cens=c[c.censored.astype(float)>0];ax.scatter(cens.time.astype(float),1-cens.S.astype(float),marker='|',color=color,s=100)
    finalrow=support[(support.condition==FINAL)&(support.horizon=='100')].iloc[0];tm=float(finalrow.t_max)
    if not truth(finalrow.identified):ax.axvspan(tm,100,color='#eeeeee');ax.text((tm+100)/2,.4,'Final tail\nnot identified',ha='center',color=GRAY,fontsize=10)
    ax.set(xlim=(0,100),ylim=(0,1.02),xlabel='Valid observation clock',ylabel='KM cumulative recovery');ax.legend(frameon=False,loc='lower right');ax.grid(alpha=.15);ax.set_title('Secondary recovery diagnostics; no supported primary recovery horizon',loc='left',weight='bold',fontsize=11)
    hs=[20,40,60,100];cells=[];labels=[]
    for name,label in [(B0,'B0'),(FINAL,'Final')]:
        s=support[support.condition==name].set_index('horizon');cells.append([s.loc[str(h),'at_risk_start'] for h in hs]);labels.append(label+' at risk')
        cells.append([s.loc[str(h),'censored_before'] for h in hs]);labels.append(label+' censored before h')
        cells.append([s.loc[str(h),'recoveries_by_horizon'] for h in hs]);labels.append(label+' recovered by h')
    tb=tableax.table(cellText=cells,rowLabels=labels,colLabels=[str(h) for h in hs],cellLoc='center',loc='center');tb.auto_set_font_size(False);tb.set_fontsize(9);tb.scale(1,1.35)
    fig.tight_layout(rect=[.05,.06,1,1]);fig.text(.02,.015,'Censoring ticks shown. Sparse late risk sets limit precision even where the KM functional is identified. No final curve is extrapolated beyond support; RMST20 is secondary.',fontsize=8)
    export(fig,'figure6_recovery_support',support)
    save(pd.DataFrame(FILES),'figures/FIGURE_MANIFEST.csv');log('Six figures exported as PNG/PDF/SVG with exact data and deterministic metadata.')

if __name__=='__main__':main()
