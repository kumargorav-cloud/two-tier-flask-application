from app import db
from datetime import datetime


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    job_type = db.Column(db.String(50), nullable=False)       # Full-time, Part-time, Contract, Remote
    experience_level = db.Column(db.String(50), nullable=False)  # Junior, Mid, Senior
    salary_min = db.Column(db.Integer, nullable=True)
    salary_max = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=False)
    apply_link = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Job {self.id} — {self.title} at {self.company}>"

    def salary_display(self):
        if self.salary_min and self.salary_max:
            return f"${self.salary_min:,} – ${self.salary_max:,}"
        elif self.salary_min:
            return f"From ${self.salary_min:,}"
        elif self.salary_max:
            return f"Up to ${self.salary_max:,}"
        return "Not specified"
