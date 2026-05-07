from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models.job import Job

jobs_bp = Blueprint("jobs", __name__)

JOB_TYPES = ["Full-time", "Part-time", "Contract", "Remote", "Internship"]
EXP_LEVELS = ["Junior", "Mid-level", "Senior", "Lead", "Any"]


@jobs_bp.route("/jobs")
def list_jobs():
    # Filters
    job_type = request.args.get("type", "")
    exp = request.args.get("exp", "")
    search = request.args.get("q", "").strip()

    query = Job.query

    if job_type:
        query = query.filter(Job.job_type == job_type)
    if exp:
        query = query.filter(Job.experience_level == exp)
    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%") |
            Job.company.ilike(f"%{search}%") |
            Job.location.ilike(f"%{search}%")
        )

    jobs = query.order_by(Job.created_at.desc()).all()

    return render_template("jobs/list.html",
        jobs=jobs,
        job_types=JOB_TYPES,
        exp_levels=EXP_LEVELS,
        active_type=job_type,
        active_exp=exp,
        search=search,
    )


@jobs_bp.route("/jobs/post", methods=["GET", "POST"])
def post_job():
    if request.method == "POST":
        title       = request.form.get("title", "").strip()
        company     = request.form.get("company", "").strip()
        location    = request.form.get("location", "").strip()
        job_type    = request.form.get("job_type", "").strip()
        exp_level   = request.form.get("experience_level", "").strip()
        salary_min  = request.form.get("salary_min", "").strip()
        salary_max  = request.form.get("salary_max", "").strip()
        description = request.form.get("description", "").strip()
        apply_link  = request.form.get("apply_link", "").strip()

        if not all([title, company, location, job_type, exp_level, description]):
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("jobs.post_job"))

        job = Job(
            title=title,
            company=company,
            location=location,
            job_type=job_type,
            experience_level=exp_level,
            salary_min=int(salary_min) if salary_min.isdigit() else None,
            salary_max=int(salary_max) if salary_max.isdigit() else None,
            description=description,
            apply_link=apply_link or None,
        )
        db.session.add(job)
        db.session.commit()
        flash("Job posted successfully!", "success")
        return redirect(url_for("jobs.job_detail", job_id=job.id))

    return render_template("jobs/post.html", job_types=JOB_TYPES, exp_levels=EXP_LEVELS)


@jobs_bp.route("/jobs/<int:job_id>")
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    return render_template("jobs/detail.html", job=job)
