"""Separate packet date labels from source publication instants; change neither."""
import sys
sys.dont_write_bytecode=True
from common import *


def main():
    api=read(ROOT/'evidence/OFFICIAL_API_IDENTITY_CHECKS.csv')
    z=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv').set_index('packet_id')
    pop=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv').set_index('event_id_v9')
    rows=[]
    for r in api.itertuples():
        p=z.loc[r.packet_id];e=pop.loc[p.event_id]
        t=pd.to_datetime(int(r.posted_epoch),unit='s',utc=True)
        local=t.tz_convert('Asia/Ho_Chi_Minh')
        stored=pd.Timestamp(e.event_timestamp)
        match=stored.tzinfo is not None and stored.tz_convert('UTC')==t
        rows.append({'packet_id':r.packet_id,'event_id':p.event_id,'packet_date_label':p.date,'api_raw_posted_epoch_seconds':r.posted_epoch,
                     'epoch_decoded_utc':t.isoformat(),'epoch_decoded_exchange_local':local.isoformat(),
                     'preserved_population_event_timestamp':e.event_timestamp,'timestamp_precision':e.timestamp_precision,
                     'same_publication_instant':match,'local_calendar_date_equals_packet_date':local.strftime('%Y-%m-%d')==p.date,
                     'conclusion':'Same preserved publication instant; packet date label is not a replacement timestamp' if match else 'UNRESOLVED_SOURCE_TIMESTAMP_DIFFERENCE_NO_AUTOMATIC_EDIT'})
    d=pd.DataFrame(rows);save(d,'evidence/SOURCE_TIMESTAMP_AXIS_AUDIT.csv')
    result={'api_packet_rows':len(d),'same_preserved_publication_instant':int(d.same_publication_instant.sum()),
            'packet_date_differs_from_exchange_local_date':int((~d.local_calendar_date_equals_packet_date).sum()),
            'timestamp_edits':0,'effective_session_rule_changed':False,
            'scope':'Epoch decoding consistency with preserved population; no external certification of API epoch semantics or new timing method'}
    (ROOT/'evidence/SOURCE_TIMESTAMP_AXIS_SUMMARY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
