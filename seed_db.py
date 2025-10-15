from app.app import app          # import the Flask instance 'app' from app/app.py
from app.models import db, Candidate

# Create tables and seed candidates
with app.app_context():
    db.create_all()  # creates tables if not exist
    if not Candidate.query.first():  # only add if empty
        db.session.add_all([
            Candidate(name='Alice'),
            Candidate(name='Bob')
        ])
        db.session.commit()
        print("Seeded candidates: Alice and Bob")
    else:
        print("Candidates already exist")


