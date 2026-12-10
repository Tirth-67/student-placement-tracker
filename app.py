"""
Student Placement Tracker - Main Flask Application.

Run locally with:
    python app.py

Access in your browser at:
    http://127.0.0.1:5000
"""

import hmac
import os
import secrets
from datetime import date, datetime
from urllib.parse import urlparse

from flask import (
    Flask,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import assistant
import database as db


def load_or_create_secret_key(instance_path):
    """Return a persistent secret key for Flask sessions and CSRF protection."""
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key

    os.makedirs(instance_path, exist_ok=True)
    key_file = os.path.join(instance_path, ".secret_key")
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as file:
            existing_key = file.read().strip()
            if existing_key:
                return existing_key

    new_key = secrets.token_hex(32)
    with open(key_file, "w", encoding="utf-8") as file:
        file.write(new_key)
    return new_key


app = Flask(__name__)
app.config["SECRET_KEY"] = load_or_create_secret_key(app.instance_path)
app.config["DATABASE"] = db.get_db_path(app)

# Ensure SQLite database and tables exist on application startup
db.init_db(app.config["DATABASE"])


# ---------------------------------------------------------------------------
# Database connection lifecycle
# ---------------------------------------------------------------------------

def get_db():
    """Get a SQLite connection for the current request."""
    if "db_conn" not in g:
        g.db_conn = db.get_connection(app.config["DATABASE"])
    return g.db_conn


@app.teardown_appcontext
def close_db(exception=None):
    """Close the SQLite connection when the request finishes."""
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


# ---------------------------------------------------------------------------
# Security: CSRF protection
# ---------------------------------------------------------------------------

def generate_csrf_token():
    """Generate and cache a CSRF token inside the user's Flask session."""
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(32)
    return session["_csrf_token"]


@app.before_request
def verify_csrf_token():
    """Verify CSRF token on every POST request (form field or X-CSRF-Token header)."""
    if request.method == "POST":
        session_token = session.get("_csrf_token")
        submitted_token = (
            request.form.get("csrf_token")
            or request.headers.get("X-CSRF-Token")
        )
        if (
            not session_token
            or not submitted_token
            or not hmac.compare_digest(session_token, submitted_token)
        ):
            abort(403, description="Invalid or missing security token. Please refresh and try again.")


# ---------------------------------------------------------------------------
# Template context and formatting helpers
# ---------------------------------------------------------------------------

@app.context_processor
def inject_globals():
    """Make CSRF token, current year, and today's date available in all templates."""
    return {
        "csrf_token": generate_csrf_token,
        "today_iso": date.today().isoformat(),
        "current_year": date.today().year,
    }


@app.template_filter("format_date")
def format_date_filter(value):
    """Format 'YYYY-MM-DD' or timestamp strings into 'Dec 10, 2026'."""
    if not value:
        return "—"
    raw = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(raw, fmt).strftime("%b %d, %Y")
        except ValueError:
            continue
    return raw


@app.template_filter("format_time")
def format_time_filter(value):
    """Format 'HH:MM' 24-hour time into '02:30 PM'."""
    if not value:
        return "—"
    raw = str(value).strip()
    try:
        return datetime.strptime(raw, "%H:%M").strftime("%I:%M %p")
    except ValueError:
        return raw


@app.template_filter("row_dict")
def row_dict_filter(row):
    """Convert a sqlite3.Row into a plain Python dictionary for JSON serialization."""
    if row is None:
        return {}
    return dict(row)


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def is_valid_date(date_str):
    """Return True if date_str matches YYYY-MM-DD."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_valid_time(time_str):
    """Return True if time_str matches HH:MM."""
    try:
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False


def is_valid_http_url(url_str):
    """Return True if url_str is a valid http:// or https:// URL."""
    parsed = urlparse(url_str)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def parse_company_form(form):
    """Validate and normalize company form input. Returns (data, errors)."""
    data = {
        "name": form.get("name", "").strip(),
        "job_role": form.get("job_role", "").strip(),
        "location": form.get("location", "").strip(),
        "job_type": form.get("job_type", "").strip(),
        "package": form.get("package", "").strip(),
        "deadline": form.get("deadline", "").strip(),
        "eligibility": form.get("eligibility", "").strip(),
        "description": form.get("description", "").strip(),
        "notes": form.get("notes", "").strip(),
    }
    errors = []

    if not data["name"]:
        errors.append("Company name is required.")
    if not data["job_role"]:
        errors.append("Job role is required.")
    if not data["location"]:
        errors.append("Company location is required.")
    if data["job_type"] not in db.JOB_TYPES:
        errors.append("Please select a valid job type.")
    if data["deadline"] and not is_valid_date(data["deadline"]):
        errors.append("Application deadline must be a valid date.")

    return data, errors


def parse_application_form(form, conn):
    """Validate and normalize job application form input. Returns (data, errors)."""
    raw_company_id = form.get("company_id", "").strip()
    data = {
        "company_id": None,
        "job_role": form.get("job_role", "").strip(),
        "application_date": form.get("application_date", "").strip(),
        "status": form.get("status", "").strip(),
        "package": form.get("package", "").strip(),
        "notes": form.get("notes", "").strip(),
    }
    errors = []

    try:
        company_id = int(raw_company_id)
        if not db.get_company_by_id(conn, company_id):
            errors.append("Selected company does not exist.")
        else:
            data["company_id"] = company_id
    except (ValueError, TypeError):
        errors.append("Please select a valid company.")

    if not data["job_role"]:
        errors.append("Job role is required.")
    if not data["application_date"] or not is_valid_date(data["application_date"]):
        errors.append("Please provide a valid application date.")
    if data["status"] not in db.APPLICATION_STATUSES:
        errors.append("Please select a valid application status.")

    return data, errors


def parse_interview_form(form, conn):
    """Validate and normalize interview form input. Returns (data, errors)."""
    raw_company_id = form.get("company_id", "").strip()
    data = {
        "company_id": None,
        "job_role": form.get("job_role", "").strip(),
        "interview_round": form.get("interview_round", "").strip(),
        "interview_date": form.get("interview_date", "").strip(),
        "interview_time": form.get("interview_time", "").strip(),
        "interview_mode": form.get("interview_mode", "").strip(),
        "meeting_link": form.get("meeting_link", "").strip(),
        "notes": form.get("notes", "").strip(),
        "result": form.get("result", "Pending").strip() or "Pending",
    }
    errors = []

    try:
        company_id = int(raw_company_id)
        if not db.get_company_by_id(conn, company_id):
            errors.append("Selected company does not exist.")
        else:
            data["company_id"] = company_id
    except (ValueError, TypeError):
        errors.append("Please select a valid company.")

    if not data["job_role"]:
        errors.append("Job role is required.")
    if data["interview_round"] not in db.INTERVIEW_ROUNDS:
        errors.append("Please select a valid interview round.")
    if not data["interview_date"] or not is_valid_date(data["interview_date"]):
        errors.append("Please provide a valid interview date.")
    if not data["interview_time"] or not is_valid_time(data["interview_time"]):
        errors.append("Please provide a valid interview time.")
    if data["interview_mode"] not in db.INTERVIEW_MODES:
        errors.append("Please select a valid interview mode.")
    if data["meeting_link"] and not is_valid_http_url(data["meeting_link"]):
        errors.append("Meeting link must start with http:// or https://.")
    if data["result"] not in db.INTERVIEW_RESULTS:
        errors.append("Please select a valid interview result.")

    return data, errors


def parse_preparation_form(form):
    """Validate and normalize preparation topic form input. Returns (data, errors)."""
    data = {
        "category": form.get("category", "").strip(),
        "title": form.get("title", "").strip(),
        "status": form.get("status", "Not Started").strip(),
        "priority": form.get("priority", "Medium").strip(),
        "target_date": form.get("target_date", "").strip(),
        "notes": form.get("notes", "").strip(),
    }
    errors = []

    if data["category"] not in db.PREPARATION_CATEGORIES:
        errors.append("Please select a valid preparation category.")
    if not data["title"]:
        errors.append("Topic title is required.")
    if data["status"] not in db.PREPARATION_STATUSES:
        errors.append("Please select a valid topic status.")
    if data["priority"] not in db.PRIORITY_LEVELS:
        errors.append("Please select a valid priority level.")
    if data["target_date"] and not is_valid_date(data["target_date"]):
        errors.append("Target completion date must be a valid date.")

    return data, errors


def parse_note_form(form):
    """Validate and normalize interview note form input. Returns (data, errors)."""
    data = {
        "title": form.get("title", "").strip(),
        "category": form.get("category", "").strip(),
        "content": form.get("content", "").strip(),
    }
    errors = []

    if not data["title"]:
        errors.append("Note title is required.")
    if data["category"] not in db.NOTE_CATEGORIES:
        errors.append("Please select a valid note category.")
    if not data["content"]:
        errors.append("Note content cannot be empty.")

    return data, errors


def flash_errors(errors):
    """Flash each validation error message to the UI."""
    for message in errors:
        flash(message, "error")


# ---------------------------------------------------------------------------
# Dashboard route
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard():
    """Render the main dashboard with live SQLite statistics."""
    conn = get_db()
    data = db.get_dashboard_data(conn)
    return render_template(
        "dashboard.html",
        active_page="dashboard",
        stats=data["stats"],
        recent_companies=data["recent_companies"],
        recent_applications=data["recent_applications"],
        upcoming_interviews=data["upcoming_interviews"],
    )


# ---------------------------------------------------------------------------
# Company Management routes
# ---------------------------------------------------------------------------

@app.route("/companies")
def companies():
    """List all tracked companies with search and job type filtering."""
    conn = get_db()
    search = request.args.get("search", "").strip()
    job_type = request.args.get("job_type", "").strip()
    if job_type and job_type not in db.JOB_TYPES:
        job_type = ""

    company_list = db.get_companies(conn, search=search, job_type=job_type)
    return render_template(
        "companies.html",
        active_page="companies",
        companies=company_list,
        job_types=db.JOB_TYPES,
        search=search,
        selected_job_type=job_type,
    )


@app.route("/companies/<int:company_id>")
def company_detail(company_id):
    """Display full company details along with related applications and interviews."""
    conn = get_db()
    company = db.get_company_by_id(conn, company_id)
    if not company:
        abort(404, description="Company not found.")

    related_applications = db.get_applications_by_company(conn, company_id)
    related_interviews = db.get_interviews_by_company(conn, company_id)
    return render_template(
        "company_detail.html",
        active_page="companies",
        company=company,
        applications=related_applications,
        interviews=related_interviews,
        job_types=db.JOB_TYPES,
    )


@app.route("/companies/add", methods=["POST"])
def add_company():
    """Create a new company record."""
    conn = get_db()
    data, errors = parse_company_form(request.form)
    if errors:
        flash_errors(errors)
        return redirect(url_for("companies"))

    db.create_company(conn, data)
    flash(f"Company '{data['name']}' added successfully.", "success")
    return redirect(url_for("companies"))


@app.route("/companies/<int:company_id>/edit", methods=["POST"])
def edit_company(company_id):
    """Update an existing company record."""
    conn = get_db()
    if not db.get_company_by_id(conn, company_id):
        abort(404, description="Company not found.")

    data, errors = parse_company_form(request.form)
    next_url = request.form.get("next", "")
    redirect_target = (
        url_for("company_detail", company_id=company_id)
        if next_url == "detail"
        else url_for("companies")
    )

    if errors:
        flash_errors(errors)
        return redirect(redirect_target)

    db.update_company(conn, company_id, data)
    flash(f"Company '{data['name']}' updated successfully.", "success")
    return redirect(redirect_target)


@app.route("/companies/<int:company_id>/delete", methods=["POST"])
def delete_company(company_id):
    """Delete a company and any linked applications or interviews."""
    conn = get_db()
    company = db.get_company_by_id(conn, company_id)
    if not company:
        flash("Company record was not found.", "error")
        return redirect(url_for("companies"))

    db.delete_company(conn, company_id)
    flash(f"Company '{company['name']}' deleted.", "success")
    return redirect(url_for("companies"))


# ---------------------------------------------------------------------------
# Job Application Tracker routes
# ---------------------------------------------------------------------------

@app.route("/applications")
def applications():
    """List job applications with search and status filtering."""
    conn = get_db()
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    if status and status not in db.APPLICATION_STATUSES:
        status = ""

    app_list = db.get_applications(conn, search=search, status=status)
    company_options = db.get_all_companies_simple(conn)
    return render_template(
        "applications.html",
        active_page="applications",
        applications=app_list,
        companies=company_options,
        statuses=db.APPLICATION_STATUSES,
        search=search,
        selected_status=status,
    )


@app.route("/applications/add", methods=["POST"])
def add_application():
    """Create a new job application linked to a company."""
    conn = get_db()
    data, errors = parse_application_form(request.form, conn)
    if errors:
        flash_errors(errors)
        return redirect(url_for("applications"))

    db.create_application(conn, data)
    flash("Job application added successfully.", "success")
    return redirect(url_for("applications"))


@app.route("/applications/<int:app_id>/edit", methods=["POST"])
def edit_application(app_id):
    """Update an existing job application."""
    conn = get_db()
    data, errors = parse_application_form(request.form, conn)
    if errors:
        flash_errors(errors)
        return redirect(url_for("applications"))

    if not db.update_application(conn, app_id, data):
        flash("Application record not found.", "error")
        return redirect(url_for("applications"))

    flash("Application updated successfully.", "success")
    return redirect(url_for("applications"))


@app.route("/applications/<int:app_id>/status", methods=["POST"])
def change_application_status(app_id):
    """Quickly update an application's status from the table."""
    conn = get_db()
    new_status = request.form.get("status", "").strip()
    if new_status not in db.APPLICATION_STATUSES:
        flash("Invalid application status selected.", "error")
        return redirect(url_for("applications"))

    if not db.update_application_status(conn, app_id, new_status):
        flash("Application record not found.", "error")
        return redirect(url_for("applications"))

    flash(f"Application status updated to '{new_status}'.", "success")
    return redirect(url_for("applications"))


@app.route("/applications/<int:app_id>/delete", methods=["POST"])
def delete_application(app_id):
    """Delete a job application."""
    conn = get_db()
    if not db.delete_application(conn, app_id):
        flash("Application record not found.", "error")
        return redirect(url_for("applications"))

    flash("Application deleted successfully.", "success")
    return redirect(url_for("applications"))


# ---------------------------------------------------------------------------
# Interview Management routes
# ---------------------------------------------------------------------------

@app.route("/interviews")
def interviews():
    """Display upcoming and completed interviews with search and filters."""
    conn = get_db()
    search = request.args.get("search", "").strip()
    interview_round = request.args.get("round", "").strip()
    mode = request.args.get("mode", "").strip()

    if interview_round and interview_round not in db.INTERVIEW_ROUNDS:
        interview_round = ""
    if mode and mode not in db.INTERVIEW_MODES:
        mode = ""

    upcoming, completed = db.get_interviews(
        conn, search=search, interview_round=interview_round, mode=mode
    )
    company_options = db.get_all_companies_simple(conn)
    return render_template(
        "interviews.html",
        active_page="interviews",
        upcoming_interviews=upcoming,
        completed_interviews=completed,
        companies=company_options,
        rounds=db.INTERVIEW_ROUNDS,
        modes=db.INTERVIEW_MODES,
        results=db.INTERVIEW_RESULTS,
        search=search,
        selected_round=interview_round,
        selected_mode=mode,
    )


@app.route("/interviews/add", methods=["POST"])
def add_interview():
    """Schedule a new interview."""
    conn = get_db()
    data, errors = parse_interview_form(request.form, conn)
    if errors:
        flash_errors(errors)
        return redirect(url_for("interviews"))

    db.create_interview(conn, data)
    flash("Interview scheduled successfully.", "success")
    return redirect(url_for("interviews"))


@app.route("/interviews/<int:interview_id>/edit", methods=["POST"])
def edit_interview(interview_id):
    """Update interview details or result."""
    conn = get_db()
    data, errors = parse_interview_form(request.form, conn)
    if errors:
        flash_errors(errors)
        return redirect(url_for("interviews"))

    if not db.update_interview(conn, interview_id, data):
        flash("Interview record not found.", "error")
        return redirect(url_for("interviews"))

    flash("Interview updated successfully.", "success")
    return redirect(url_for("interviews"))


@app.route("/interviews/<int:interview_id>/delete", methods=["POST"])
def delete_interview(interview_id):
    """Delete an interview record."""
    conn = get_db()
    if not db.delete_interview(conn, interview_id):
        flash("Interview record not found.", "error")
        return redirect(url_for("interviews"))

    flash("Interview deleted successfully.", "success")
    return redirect(url_for("interviews"))


# ---------------------------------------------------------------------------
# Placement Preparation Tracker routes
# ---------------------------------------------------------------------------

@app.route("/preparation")
def preparation():
    """Display preparation topics, filters, and dynamic completion percentage."""
    conn = get_db()
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()
    priority = request.args.get("priority", "").strip()

    if category and category not in db.PREPARATION_CATEGORIES:
        category = ""
    if status and status not in db.PREPARATION_STATUSES:
        status = ""
    if priority and priority not in db.PRIORITY_LEVELS:
        priority = ""

    topics, summary = db.get_preparation_topics(
        conn, search=search, category=category, status=status, priority=priority
    )
    return render_template(
        "preparation.html",
        active_page="preparation",
        topics=topics,
        summary=summary,
        categories=db.PREPARATION_CATEGORIES,
        statuses=db.PREPARATION_STATUSES,
        priorities=db.PRIORITY_LEVELS,
        search=search,
        selected_category=category,
        selected_status=status,
        selected_priority=priority,
    )


@app.route("/preparation/add", methods=["POST"])
def add_preparation_topic():
    """Add a new placement preparation topic."""
    conn = get_db()
    data, errors = parse_preparation_form(request.form)
    if errors:
        flash_errors(errors)
        return redirect(url_for("preparation"))

    db.create_preparation_topic(conn, data)
    flash(f"Topic '{data['title']}' added to preparation tracker.", "success")
    return redirect(url_for("preparation"))


@app.route("/preparation/<int:topic_id>/edit", methods=["POST"])
def edit_preparation_topic(topic_id):
    """Update a preparation topic."""
    conn = get_db()
    data, errors = parse_preparation_form(request.form)
    if errors:
        flash_errors(errors)
        return redirect(url_for("preparation"))

    if not db.update_preparation_topic(conn, topic_id, data):
        flash("Preparation topic not found.", "error")
        return redirect(url_for("preparation"))

    flash(f"Topic '{data['title']}' updated successfully.", "success")
    return redirect(url_for("preparation"))


@app.route("/preparation/<int:topic_id>/status", methods=["POST"])
def change_preparation_status(topic_id):
    """Quick-toggle preparation topic status."""
    conn = get_db()
    new_status = request.form.get("status", "").strip()
    if new_status not in db.PREPARATION_STATUSES:
        flash("Invalid preparation status selected.", "error")
        return redirect(url_for("preparation"))

    if not db.update_preparation_status(conn, topic_id, new_status):
        flash("Preparation topic not found.", "error")
        return redirect(url_for("preparation"))

    flash(f"Topic marked as '{new_status}'.", "success")
    return redirect(url_for("preparation"))


@app.route("/preparation/<int:topic_id>/delete", methods=["POST"])
def delete_preparation_topic(topic_id):
    """Delete a preparation topic."""
    conn = get_db()
    if not db.delete_preparation_topic(conn, topic_id):
        flash("Preparation topic not found.", "error")
        return redirect(url_for("preparation"))

    flash("Preparation topic deleted.", "success")
    return redirect(url_for("preparation"))


# ---------------------------------------------------------------------------
# Interview Notes routes
# ---------------------------------------------------------------------------

@app.route("/notes")
def notes():
    """Display saved interview notes with search and category filtering."""
    conn = get_db()
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    if category and category not in db.NOTE_CATEGORIES:
        category = ""

    note_list = db.get_notes(conn, search=search, category=category)
    return render_template(
        "notes.html",
        active_page="notes",
        notes=note_list,
        categories=db.NOTE_CATEGORIES,
        search=search,
        selected_category=category,
    )


@app.route("/notes/add", methods=["POST"])
def add_note():
    """Create a new interview note."""
    conn = get_db()
    data, errors = parse_note_form(request.form)
    if errors:
        flash_errors(errors)
        return redirect(url_for("notes"))

    db.create_note(conn, data)
    flash(f"Note '{data['title']}' saved successfully.", "success")
    return redirect(url_for("notes"))


@app.route("/notes/<int:note_id>/edit", methods=["POST"])
def edit_note(note_id):
    """Update an existing interview note."""
    conn = get_db()
    data, errors = parse_note_form(request.form)
    if errors:
        flash_errors(errors)
        return redirect(url_for("notes"))

    if not db.update_note(conn, note_id, data):
        flash("Note record not found.", "error")
        return redirect(url_for("notes"))

    flash(f"Note '{data['title']}' updated successfully.", "success")
    return redirect(url_for("notes"))


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
def delete_note(note_id):
    """Delete an interview note."""
    conn = get_db()
    if not db.delete_note(conn, note_id):
        flash("Note record not found.", "error")
        return redirect(url_for("notes"))

    flash("Note deleted successfully.", "success")
    return redirect(url_for("notes"))


# ---------------------------------------------------------------------------
# Local AI Support Assistant API
# ---------------------------------------------------------------------------

@app.route("/api/assistant", methods=["POST"])
def api_assistant():
    """Answer user questions about the app and live placement data."""
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    current_page = str(payload.get("current_page", "dashboard")).strip()

    if not message:
        return jsonify({"error": "Please type a question first."}), 400

    conn = get_db()
    response_data = assistant.build_assistant_reply(message, current_page, conn)
    return jsonify(response_data)


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(500)
def handle_http_error(error):
    """Render a clean, user-friendly error page for HTTP errors."""
    code = getattr(error, "code", 500)
    titles = {
        400: "Bad Request",
        403: "Forbidden Request",
        404: "Page Not Found",
        500: "Something Went Wrong",
    }
    return (
        render_template(
            "error.html",
            active_page="",
            error_code=code,
            error_title=titles.get(code, "Unexpected Error"),
            error_message=getattr(
                error, "description", "An unexpected error occurred."
            ),
        ),
        code,
    )


if __name__ == "__main__":
    # Bind strictly to localhost (127.0.0.1) on port 5000 for local development
    app.run(host="127.0.0.1", port=5000, debug=True)

