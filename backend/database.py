import os
from pathlib import Path
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, Text, ForeignKey, Date, DateTime, Boolean
from sqlalchemy.engine import Engine

DATABASE_URL = os.getenv('ACCOUNTABLE_DATABASE_URL', f"sqlite:///{Path(__file__).resolve().parent.parent / 'accountable.db'}")
def make_engine(url: str = DATABASE_URL) -> Engine:
    return create_engine(url, connect_args={'check_same_thread': False} if url.startswith('sqlite') else {}, future=True)

engine = make_engine()
metadata = MetaData()
organizations = Table('organizations', metadata, Column('id', Integer, primary_key=True), Column('name', String(160), nullable=False), Column('website', String(255)), Column('industry', String(100)), Column('notes', Text))
contacts = Table('contacts', metadata, Column('id', Integer, primary_key=True), Column('first_name', String(100), nullable=False), Column('last_name', String(100), nullable=False), Column('email', String(254)), Column('phone', String(80)), Column('job_title', String(120)), Column('organization_id', ForeignKey('organizations.id', ondelete='RESTRICT')), Column('status', String(20), nullable=False, default='Lead'))
deals = Table('deals', metadata, Column('id', Integer, primary_key=True), Column('name', String(180), nullable=False), Column('organization_id', ForeignKey('organizations.id', ondelete='RESTRICT'), nullable=False), Column('contact_id', ForeignKey('contacts.id', ondelete='RESTRICT')), Column('stage', String(20), nullable=False), Column('value', Float, nullable=False, default=0), Column('probability', Integer, nullable=False), Column('close_date', Date), Column('position', Integer, nullable=False, default=0), Column('created_at', DateTime, nullable=False))
activities = Table('activities', metadata, Column('id', Integer, primary_key=True), Column('type', String(20), nullable=False), Column('description', Text, nullable=False), Column('occurred_at', DateTime, nullable=False), Column('contact_id', ForeignKey('contacts.id', ondelete='RESTRICT')), Column('deal_id', ForeignKey('deals.id', ondelete='RESTRICT')), Column('follow_up_date', Date), Column('follow_up_done', Boolean, nullable=False, default=False))
stage_events = Table('stage_events', metadata, Column('id', Integer, primary_key=True), Column('deal_id', ForeignKey('deals.id', ondelete='RESTRICT'), nullable=False), Column('old_stage', String(20), nullable=False), Column('new_stage', String(20), nullable=False), Column('created_at', DateTime, nullable=False))
metadata.create_all(engine)
