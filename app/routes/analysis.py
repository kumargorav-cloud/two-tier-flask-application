import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models.analysis import Analysis
from app.services import analyze_resume, extract_text_from_pdf

analysis_bp = Blueprint("analysis", __name__)

ALLOWED_EXTENSIONS = {"pdf", "txt"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@analysis_bp.route("/analyze", methods=["GET", "POST"])
def analyze():
    if request.method == "GET":
        prefill_jd = request.args.get("jd", "")
        prefill_title = request.args.get("title", "")
        return render_template("analyze.html", prefill_jd=prefill_jd, prefill_title=prefill_title)

    # --- handle POST ---
    job_title = request.form.get("job_title", "").strip()
    job_description = request.form.get("job_description", "").strip()
    resume_text = request.form.get("resume_text", "").strip()

    # PDF upload takes priority over pasted text
    file = request.files.get("resume_file")
    if file and file.filename and allowed_file(file.filename):
        if file.filename.endswith(".pdf"):
            try:
                resume_text = extract_text_from_pdf(file)
            except Exception as e:
                flash(f"Could not read PDF: {e}", "error")
                return redirect(url_for("analysis.analyze"))
        else:
            resume_text = file.read().decode("utf-8", errors="ignore")

    if not job_title or not job_description or not resume_text:
        flash("Please fill in all fields (job title, job description, and resume).", "error")
        return redirect(url_for("analysis.analyze"))

    try:
        result = analyze_resume(resume_text, job_description, job_title)
    except Exception as e:
        flash(f"Analysis failed: {e}", "error")
        return redirect(url_for("analysis.analyze"))

    record = Analysis(
        job_title=job_title,
        job_description=job_description,
        resume_text=resume_text,
        match_score=result.get("match_score"),
        strengths=json.dumps(result.get("strengths", [])),
        gaps=json.dumps(result.get("gaps", [])),
        recommendations=json.dumps(result.get("recommendations", [])),
        summary=result.get("summary"),
    )
    db.session.add(record)
    db.session.commit()

    return redirect(url_for("analysis.result", analysis_id=record.id))


@analysis_bp.route("/result/<int:analysis_id>")
def result(analysis_id):
    record = Analysis.query.get_or_404(analysis_id)
    strengths = json.loads(record.strengths or "[]")
    gaps = json.loads(record.gaps or "[]")
    recommendations = json.loads(record.recommendations or "[]")
    return render_template(
        "result.html",
        record=record,
        strengths=strengths,
        gaps=gaps,
        recommendations=recommendations,
    )


@analysis_bp.route("/history")
def history():
    analyses = Analysis.query.order_by(Analysis.created_at.desc()).all()
    return render_template("history.html", analyses=analyses)


@analysis_bp.route("/api/analysis/<int:analysis_id>")
def api_result(analysis_id):
    record = Analysis.query.get_or_404(analysis_id)
    return jsonify({
        "id": record.id,
        "job_title": record.job_title,
        "match_score": record.match_score,
        "summary": record.summary,
        "strengths": json.loads(record.strengths or "[]"),
        "gaps": json.loads(record.gaps or "[]"),
        "recommendations": json.loads(record.recommendations or "[]"),
        "created_at": record.created_at.isoformat(),
    })
