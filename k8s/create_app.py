# app/app.py
from flask import Flask, jsonify, request
from app.models import db, Candidate, Vote

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:postgres@db:5432/voting'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.secret_key = 'dev-secret-please-change'

    db.init_app(app)

    @app.route('/health')
    def health():
        return jsonify({'status':'ok'})

    @app.route('/candidates', methods=['GET'])
    def candidates():
        all_candidates = Candidate.query.all()
        return jsonify([c.serialize() for c in all_candidates])

    @app.route('/vote', methods=['POST'])
    def vote():
        data = request.get_json()
        voter_id = data.get('voter_id')
        candidate_id = data.get('candidate_id')

        if Vote.query.filter_by(voter_id=voter_id).first():
            return jsonify({'error':'voter already voted'}), 400

        new_vote = Vote(voter_id=voter_id, candidate_id=candidate_id)
        db.session.add(new_vote)
        db.session.commit()
        return jsonify({'status':'vote recorded'})

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)

