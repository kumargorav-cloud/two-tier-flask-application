from app import db
from datetime import datetime


class Analysis(db.Model):
    __tablename__ = "analyses"

    id = db.Column(db.Integer, primary_key=True)
    job_title = db.Column(db.String(200), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    resume_text = db.Column(db.Text, nullable=False)

    match_score = db.Column(db.Integer, nullable=True)         # 0–100
    strengths = db.Column(db.Text, nullable=True)              # JSON array string
    gaps = db.Column(db.Text, nullable=True)                   # JSON array string
    recommendations = db.Column(db.Text, nullable=True)        # JSON array string
    summary = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Analysis {self.id} — {self.job_title} ({self.match_score}%)>"
