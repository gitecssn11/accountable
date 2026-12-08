from datetime import date, datetime, timedelta
import argparse
from .database import engine, metadata, organizations, contacts, deals, activities, stage_events

def seed(reset: bool = False):
    if reset:
        metadata.drop_all(engine)
    metadata.create_all(engine)
    with engine.begin() as conn:
        if conn.execute(organizations.select().limit(1)).first(): return
        orgs = [{'name': n, 'industry': i, 'website': f'https://{n.lower().replace(" ", "")}.example'} for n,i in [('Verdant Foods','Food'),('Meridian Labs','Healthcare'),('Oak & Field','Retail'),('Northstar Health','Healthcare'),('Luma Works','Technology'),('Atlas Goods','Manufacturing')]]
        org_ids = conn.execute(organizations.insert().returning(organizations.c.id), orgs).scalars().all()
        cs=[]
        names=[('Maya','Patel','Customer'),('Olivia','Chen','Qualified'),('Noah','Williams','Lead'),('Amara','Singh','Customer'),('Ethan','Brooks','Lead'),('Isabel','Garcia','Qualified')]
        for i,(first,last,status) in enumerate(names): cs.append({'first_name':first,'last_name':last,'email':f'{first.lower()}@example.com','job_title':'Operations Director','organization_id':org_ids[i],'status':status})
        cids=conn.execute(contacts.insert().returning(contacts.c.id),cs).scalars().all()
        stages=['New','Qualified','Proposal','Negotiation','Won','Lost']
        probs=[10,25,50,75,100,0]
        rows=[]
        for i,stage in enumerate(stages):
            rows.append({'name':f'{stage} opportunity','organization_id':org_ids[i], 'contact_id':cids[i], 'stage':stage,'value':(i+2)*12500,'probability':probs[i], 'close_date': date.today()+timedelta(days=[20,30,-3,15,-30,-45][i]),'position':0,'created_at':datetime.utcnow()})
        dids=conn.execute(deals.insert().returning(deals.c.id),rows).scalars().all()
        for i in range(6):
            conn.execute(activities.insert(), {'type':['Call','Email','Note'][i%3], 'description':['Discussed next steps','Shared revised proposal','Initial discovery'][i%3], 'occurred_at':datetime.utcnow()-timedelta(days=i), 'contact_id':cids[i], 'follow_up_date': date.today()+timedelta(days=i-2) if i<4 else None, 'follow_up_done':False})
        conn.execute(stage_events.insert(), {'deal_id':dids[4], 'old_stage':'Negotiation','new_stage':'Won','created_at':datetime.utcnow()-timedelta(days=10)})

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reset',action='store_true'); seed(parser.parse_args().reset)
