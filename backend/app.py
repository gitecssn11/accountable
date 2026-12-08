from datetime import date, datetime, timedelta
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update, delete, func, or_, and_
from .database import engine, organizations, contacts, deals, activities, stage_events
from .seed import seed

STAGES=['New','Qualified','Proposal','Negotiation','Won','Lost']; PROBS=dict(zip(STAGES,[10,25,50,75,100,0]))
app=FastAPI(title='Accountable API')
app.add_middleware(CORSMiddleware,allow_origins=['http://127.0.0.1:5173','http://localhost:5173'],allow_methods=['*'],allow_headers=['*'])
seed()

def dump(row):
    d=dict(row._mapping); return {k:(v.isoformat() if hasattr(v,'isoformat') else v) for k,v in d.items()}

def validate(kind: str, data: dict, existing=None):
    merged={**(dict(existing._mapping) if existing is not None else {}), **data}
    if kind=='organizations' and not str(merged.get('name','')).strip(): raise HTTPException(422,'Organization name is required')
    if kind=='contacts':
        if not str(merged.get('first_name','')).strip() or not str(merged.get('last_name','')).strip(): raise HTTPException(422,'First and last name are required')
        email=merged.get('email')
        if email and ('@' not in email or email.startswith('@') or email.endswith('@')): raise HTTPException(422,'Enter a valid email address')
        if merged.get('status') not in ('Lead','Qualified','Customer'): raise HTTPException(422,'Status must be Lead, Qualified, or Customer')
    if kind=='deals':
        if not str(merged.get('name','')).strip(): raise HTTPException(422,'Deal name is required')
        if merged.get('stage') not in STAGES: raise HTTPException(422,'Choose a valid deal stage')
        if float(merged.get('value') or 0)<0: raise HTTPException(422,'Deal value cannot be negative')
        if not 0<=int(merged.get('probability',0))<=100: raise HTTPException(422,'Probability must be between 0 and 100')
        with engine.connect() as c:
            if not c.execute(select(organizations.c.id).where(organizations.c.id==merged.get('organization_id'))).first(): raise HTTPException(422,'Choose an existing organization')
            contact_id=merged.get('contact_id')
            if contact_id:
                person=c.execute(select(contacts).where(contacts.c.id==contact_id)).first()
                if not person or person.organization_id!=merged.get('organization_id'): raise HTTPException(422,'The primary contact must belong to the selected organization')
    if kind=='activities':
        if bool(merged.get('contact_id'))==bool(merged.get('deal_id')): raise HTTPException(422,'An activity must belong to exactly one contact or deal')
        if not str(merged.get('description','')).strip(): raise HTTPException(422,'Activity description is required')
        if merged.get('type') not in ('Note','Call','Email'): raise HTTPException(422,'Activity type must be Note, Call, or Email')
def rows(table, order=None):
    with engine.connect() as c: return [dump(r) for r in c.execute(select(table).order_by(order if order is not None else table.c.id)).all()]

@app.get('/api/health')
def health(): return {'status':'ok'}

@app.get('/api/{kind}')
def list_records(kind: str, search: str='', status: str|None=None):
    if kind=='dashboard': return dashboard()
    if kind=='pipeline': return pipeline()
    table={'organizations':organizations,'contacts':contacts,'deals':deals,'activities':activities}.get(kind)
    if table is None: raise HTTPException(404,'Unknown record type')
    query=select(table)
    if search:
        fields=[col for col in table.c if isinstance(col.type,String) or isinstance(col.type,Text)]
        query=query.where(or_(*[col.ilike(f'%{search}%') for col in fields]))
    if kind=='contacts' and status: query=query.where(contacts.c.status==status)
    if kind=='organizations':
        with engine.connect() as c: return [dump(r) for r in c.execute(query.order_by(table.c.id)).all()]
    with engine.connect() as c: result=[dump(r) for r in c.execute(query.order_by(table.c.id)).all()]
    with engine.connect() as c:
        orgmap={r.id:r.name for r in c.execute(select(organizations.c.id,organizations.c.name)).all()}
        if kind=='contacts': return [{**r,'organization':orgmap.get(r.get('organization_id'))} for r in result]
        if kind=='deals': return [{**r,'organization':orgmap.get(r.get('organization_id'))} for r in result]
    return result

@app.post('/api/{kind}',status_code=201)
def create_record(kind: str, payload: dict):
    table={'organizations':organizations,'contacts':contacts,'deals':deals,'activities':activities}.get(kind)
    if table is None: raise HTTPException(404,'Unknown record type')
    data={k:v for k,v in payload.items() if k in table.c and k!='id'}
    if kind=='deals':
        data.setdefault('stage','New')
        if data['stage'] not in PROBS: raise HTTPException(422,'Choose a valid deal stage')
        data.setdefault('probability',PROBS[data['stage']]); data.setdefault('position',0); data.setdefault('created_at',datetime.utcnow())
    if kind=='contacts': data.setdefault('status','Lead')
    validate(kind,data)
    for k,v in data.items():
        if k.endswith('_date') and v: data[k]=date.fromisoformat(v) if isinstance(v,str) else v
        if k.endswith('_at') and isinstance(v,str): data[k]=datetime.fromisoformat(v)
    try:
        with engine.begin() as c: rid=c.execute(table.insert().values(**data).returning(table.c.id)).scalar_one()
    except Exception as exc: raise HTTPException(422,str(exc))
    return dump(engine.connect().execute(select(table).where(table.c.id==rid)).one())

@app.patch('/api/{kind}/{rid}')
def patch_record(kind: str,rid:int,payload:dict):
    table={'organizations':organizations,'contacts':contacts,'deals':deals,'activities':activities}.get(kind)
    if table is None: raise HTTPException(404,'Unknown record type')
    data={k:v for k,v in payload.items() if k in table.c and k!='id'}
    with engine.begin() as c:
        old=c.execute(select(table).where(table.c.id==rid)).first()
        if not old: raise HTTPException(404,'Record not found')
        validate(kind,data,old)
        if kind=='deals' and data.get('stage') and data['stage']!=old.stage:
            previous=old.stage; stage=data['stage']; data['probability']=PROBS[stage]
            data['close_date']=date.today() if stage in ('Won','Lost') else None
            data['position']=c.execute(select(func.count()).select_from(deals).where(deals.c.stage==stage)).scalar_one()
            c.execute(stage_events.insert().values(deal_id=rid,old_stage=previous,new_stage=stage,created_at=datetime.utcnow()))
            prior_ids=c.execute(select(deals.c.id).where(and_(deals.c.stage==previous,deals.c.id!=rid)).order_by(deals.c.position,deals.c.id)).scalars().all()
            for index,prior_id in enumerate(prior_ids): c.execute(update(deals).where(deals.c.id==prior_id).values(position=index))
        for k,v in list(data.items()):
            if k.endswith('_date') and isinstance(v,str): data[k]=date.fromisoformat(v) if v else None
            if k.endswith('_at') and isinstance(v,str): data[k]=datetime.fromisoformat(v)
        if data: c.execute(update(table).where(table.c.id==rid).values(**data))
        result=c.execute(select(table).where(table.c.id==rid)).one()
    return dump(result)

@app.delete('/api/{kind}/{rid}',status_code=204)
def delete_record(kind:str,rid:int):
    table={'organizations':organizations,'contacts':contacts,'deals':deals,'activities':activities}.get(kind)
    if table is None: raise HTTPException(404,'Unknown record type')
    links=[]
    if kind=='organizations': links=[contacts.c.organization_id==rid,deals.c.organization_id==rid]
    if kind=='contacts': links=[deals.c.contact_id==rid,activities.c.contact_id==rid]
    if kind=='deals': links=[activities.c.deal_id==rid,stage_events.c.deal_id==rid]
    with engine.begin() as c:
        if not c.execute(select(table.c.id).where(table.c.id==rid)).first(): raise HTTPException(404,'Record not found')
        if any(c.execute(select(func.count()).select_from(t).where(cond)).scalar() for t,cond in zip(([contacts,deals] if kind=='organizations' else [deals,activities] if kind=='contacts' else [activities,stage_events]),links)): raise HTTPException(409,'Remove linked records before deleting this record')
        c.execute(delete(table).where(table.c.id==rid))

@app.get('/api/deals/{rid}/timeline')
def deal_timeline(rid:int): return timeline(rid,'deal')
@app.get('/api/contacts/{rid}/timeline')
def contact_timeline(rid:int):
    with engine.connect() as c:
        d=c.execute(select(deals.c.id).where(deals.c.contact_id==rid)).scalars().all()
        acts=c.execute(select(activities).where(or_(activities.c.contact_id==rid, activities.c.deal_id.in_(d)))).all()
        events=c.execute(select(stage_events).where(stage_events.c.deal_id.in_(d))).all()
    return sorted([{**dump(a),'kind':'activity'} for a in acts]+[{**dump(e),'kind':'stage_change','description':f"Moved from {e.old_stage} to {e.new_stage}"} for e in events],key=lambda x: x.get('occurred_at',x.get('created_at','')),reverse=True)
def timeline(rid,owner):
    with engine.connect() as c:
        acts=c.execute(select(activities).where(activities.c.deal_id==rid if owner=='deal' else activities.c.contact_id==rid)).all()
        evs=c.execute(select(stage_events).where(stage_events.c.deal_id==rid)).all()
    return sorted([{**dump(a),'kind':'activity'} for a in acts]+[{**dump(e),'kind':'stage_change','description':f"Moved from {e.old_stage} to {e.new_stage}"} for e in evs],key=lambda x:x.get('occurred_at',x.get('created_at','')),reverse=True)

@app.get('/api/dashboard')
def dashboard():
    ds=rows(deals); acts=rows(activities); evs=rows(stage_events)
    open_deals=[d for d in ds if d['stage'] not in ('Won','Lost')]
    stage_data=[{'stage':s,'value':sum(d['value'] for d in ds if d['stage']==s),'weighted':sum(d['value']*d['probability']/100 for d in ds if d['stage']==s),'count':sum(d['stage']==s for d in ds)} for s in STAGES]
    months=[]
    for offset in range(5,-1,-1):
        today=date.today(); month=(today.month-offset-1)%12+1; year=today.year-(1 if today.month-offset<=0 else 0)
        matches=[d for d in ds if d['stage']=='Won' and d['close_date'] and d['close_date'][:7]==f'{year:04}-{month:02}']
        months.append({'month':f'{year:04}-{month:02}','count':len(matches),'revenue':sum(d['value'] for d in matches)})
    activities_feed=[{**a,'kind':'activity'} for a in acts]+[{**e,'kind':'stage_change','description':f"Moved from {e['old_stage']} to {e['new_stage']}"} for e in evs]
    activities_feed.sort(key=lambda x:x.get('occurred_at',x.get('created_at','')),reverse=True)
    follows=[{**a,'contact':next((f"{c['first_name']} {c['last_name']}" for c in rows(contacts) if c['id']==a['contact_id']),None),'deal':next((d['name'] for d in ds if d['id']==a['deal_id']),None)} for a in acts if a['follow_up_date'] and not a['follow_up_done']]
    return {'open_value':sum(d['value'] for d in open_deals),'weighted_value':sum(d['value']*d['probability']/100 for d in open_deals),'open_count':len(open_deals),'stages':stage_data,'won_by_month':months,'activities':activities_feed[:12],'follow_ups':follows}

@app.get('/api/pipeline')
def pipeline(): return {'stages':STAGES,'deals':rows(deals, deals.c.position)}

@app.post('/api/pipeline/move')
def move_deal(payload: dict):
    rid=int(payload.get('id',0)); stage=payload.get('stage'); position=max(0,int(payload.get('position',0)))
    if stage not in STAGES: raise HTTPException(422,'Choose a valid deal stage')
    with engine.begin() as c:
        old=c.execute(select(deals).where(deals.c.id==rid)).first()
        if not old: raise HTTPException(404,'Deal not found')
        if old.stage!=stage:
            c.execute(update(deals).where(deals.c.id==rid).values(stage=stage,probability=PROBS[stage],close_date=date.today() if stage in ('Won','Lost') else None))
            c.execute(stage_events.insert().values(deal_id=rid,old_stage=old.stage,new_stage=stage,created_at=datetime.utcnow()))
        peers=list(c.execute(select(deals.c.id).where(and_(deals.c.stage==stage,deals.c.id!=rid)).order_by(deals.c.position,deals.c.id)).scalars())
        position=min(position,len(peers)); peers.insert(position,rid)
        for index,deal_id in enumerate(peers): c.execute(update(deals).where(deals.c.id==deal_id).values(position=index))
    return {'id':rid,'stage':stage,'position':position}
