from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)

def test_dashboard_has_persisted_summary():
    response = client.get('/api/dashboard')
    assert response.status_code == 200
    assert {'open_value', 'weighted_value', 'stages', 'won_by_month', 'activities', 'follow_ups'} <= response.json().keys()

def test_deal_stage_update_records_transition():
    deals = client.get('/api/deals').json()
    assert deals
    deal = deals[0]
    response = client.patch(f"/api/deals/{deal['id']}", json={'stage': 'Negotiation'})
    assert response.status_code == 200
    assert response.json()['probability'] == 75
    events = client.get(f"/api/deals/{deal['id']}/timeline").json()
    assert any(item['kind'] == 'stage_change' for item in events)

def test_delete_organization_with_contacts_is_blocked():
    org = client.get('/api/organizations').json()[0]
    response = client.delete(f"/api/organizations/{org['id']}")
    assert response.status_code == 409

def test_contact_email_and_deal_probability_are_validated():
    bad_contact = client.post('/api/contacts', json={'first_name': 'Ari', 'last_name': 'Lane', 'email': 'not-an-email'})
    assert bad_contact.status_code == 422
    deal = client.get('/api/deals').json()[0]
    bad_probability = client.patch(f"/api/deals/{deal['id']}", json={'probability': 101})
    assert bad_probability.status_code == 422

def test_deal_contact_must_match_organization():
    organizations = client.get('/api/organizations').json()
    contacts = client.get('/api/contacts').json()
    response = client.post('/api/deals', json={
        'name': 'Mismatched relationship', 'organization_id': organizations[0]['id'],
        'contact_id': contacts[1]['id'], 'stage': 'New', 'value': 1000,
    })
    assert response.status_code == 422

def test_activity_requires_exactly_one_owner():
    response = client.post('/api/activities', json={
        'type': 'Note', 'description': 'Discovery notes', 'occurred_at': '2026-12-08T12:00:00',
    })
    assert response.status_code == 422

def test_pipeline_order_is_saved():
    first = client.get('/api/deals').json()[0]
    second = client.post('/api/deals', json={
        'name': 'Second new deal', 'organization_id': first['organization_id'],
        'stage': 'New', 'value': 5000,
    }).json()
    response = client.post('/api/pipeline/move', json={'id': first['id'], 'stage': 'New', 'position': 1})
    assert response.status_code == 200
    ordered = sorted((d for d in client.get('/api/deals').json() if d['stage'] == 'New'), key=lambda d: d['position'])
    assert [d['id'] for d in ordered] == [second['id'], first['id']]
