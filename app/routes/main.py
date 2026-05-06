from flask import Blueprint, render_template
from app.models.analysis import Analysis

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    recent = Analysis.query.order_by(Analysis.created_at.desc()).limit(5).all()
    return render_template("index.html", recent=recent)
