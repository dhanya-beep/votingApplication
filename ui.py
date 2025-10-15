from flask import Flask, render_template, request
from app.models import db, Candidate, Vote
from app.config import Config

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

@app.route('/vote_form', methods=['GET', 'POST'])
def vote_form():
    message = None
    candidates = Candidate.query.all()
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        candidate_id = request.form['candidate_id']

        if Vote.query.filter_by(voter_id=voter_id).first():
            message = "You have already voted!"
        else:
            vote = Vote(voter_id=voter_id, candidate_id=candidate_id)
            db.session.add(vote)
            db.session.commit()
            message = "Vote recorded!"
    return render_template('vote.html', candidates=candidates, message=message)

if __name__ == '__main__':
    app.run(port=5001, debug=True)

