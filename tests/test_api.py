import json
import pytest
from app.app import app
from app.models import db, Candidate


@pytest.fixture
def client(tmp_path, monkeypatch):
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as c:
        with app.app_context():
            db.create_all()
            db.session.add(Candidate(name='Alice'))
            db.session.add(Candidate(name='Bob'))
            db.session.commit()
        yield c


def test_health(client):
    rv = client.get('/health')
    assert rv.status_code == 200


def test_vote(client):
    body = {'voter_id': 'user123', 'candidate_id': 1}
    rv = client.post('/vote', json=body)
    assert rv.status_code == 201
    # double voting
    rv2 = client.post('/vote', json=body)
    assert rv2.status_code == 403
