from flask import Flask, request, jsonify
from flask_wtf import CSRFProtect
from app.models import db, Candidate, Vote
from app.config import Config
from flask import render_template, request, redirect, url_for, flash
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(Config)

# Initialize DB (SQLAlchemy)
db.init_app(app)

# CSRF protection
csrf = CSRFProtect(app)


@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

from flask import Flask, request, jsonify
from flask_wtf import CSRFProtect
from app.models import db, Candidate, Vote
from app.config import Config
from flask import render_template, request, redirect, url_for, flash
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(Config)

# Initialize DB (SQLAlchemy)
db.init_app(app)

# CSRF protection
csrf = CSRFProtect(app)


@app.route('/health')
def health():
    return jsonify({'status': 'ok'})


@app.route('/candidates', methods=['GET'])
def list_candidates():
    candidates = Candidate.query.all()
    return jsonify([c.serialize() for c in candidates])


@app.route('/vote', methods=['POST'])
@csrf.exempt
def vote():
    # Expect JSON body
    if not request.is_json:
        return jsonify({'error': 'JSON required'}), 415

    json_in = request.get_json()

    # Minimal validation
    if 'voter_id' not in json_in or 'candidate_id' not in json_in:
        return jsonify({'error': 'voter_id and candidate_id required'}), 400

    voter_id = json_in['voter_id']
    candidate_id = json_in['candidate_id']

    # Prevent double voting
    if Vote.query.filter_by(voter_id=voter_id).first():
        return jsonify({'error': 'voter already voted'}), 403

    vote = Vote(voter_id=voter_id, candidate_id=candidate_id)
    db.session.add(vote)
    db.session.commit()

    return jsonify({'status': 'vote recorded'}), 201


@csrf.exempt  # exempt for now to make simple UI work
@app.route('/vote_form', methods=['GET', 'POST'])
def vote_form():
    message = None
    candidates = Candidate.query.all()

    if request.method == 'POST':
        voter_id = request.form['voter_id']
        candidate_id = request.form['candidate_id']

        existing_vote = Vote.query.filter_by(voter_id=voter_id).first()
        if existing_vote:
            message = "You have already voted!"
        else:
            vote = Vote(voter_id=voter_id, candidate_id=candidate_id)
            db.session.add(vote)
            db.session.commit()
            message = "Vote recorded!"

    return render_template('vote.html', candidates=candidates, message=message)


@app.route('/')
@app.route('/dashboard')
def dashboard():
    # Get all candidates
    candidates = Candidate.query.all()
    
    # Get vote counts per candidate
    vote_counts_query = db.session.query(
        Vote.candidate_id,
        func.count(Vote.id).label('votes')
    ).group_by(Vote.candidate_id).all()
    
    # Create a dictionary of candidate_id -> vote_count
    vote_dict = {vc.candidate_id: vc.votes for vc in vote_counts_query}
    
    # Calculate total votes
    total_votes = sum(vote_dict.values())
    
    # Format data for template
    candidates_data = []
    for candidate in candidates:
        votes = vote_dict.get(candidate.id, 0)
        percentage = round((votes / total_votes * 100), 1) if total_votes > 0 else 0
        candidates_data.append({
            'id': candidate.id,
            'name': candidate.name,
            'votes': votes,
            'percentage': percentage
        })
    
    # Sort by votes descending
    candidates_data.sort(key=lambda x: x['votes'], reverse=True)
    
    return render_template('dashboard.html', 
                         candidates=candidates_data, 
                         total_votes=total_votes)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
