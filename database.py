"""
Database module for the Student Placement Tracker.

This module manages:
- SQLite database connection (stored in the `instance/` folder).
- Automatic table creation on first run with proper foreign keys.
- Parameterized CRUD (Create, Read, Update, Delete) helper functions
  for Companies, Applications, Interviews, Preparation Topics, and Notes.
- Dynamic dashboard statistics queries.
"""

import os
import sqlite3
from datetime import date

# Shared option constants used across database constraints, validation, and UI
JOB_TYPES = ["Internship", "Full-time", "Part-time"]

APPLICATION_STATUSES = [
    "Interested",
    "Applied",
    "Online Assessment",
    "Technical Interview",
    "HR Interview",
    "Selected",
    "Rejected",
    "Withdrawn",
]

INTERVIEW_ROUNDS = [
    "Online Assessment",
    "Technical Round 1",
    "Technical Round 2",
    "HR Interview",
    "Managerial Round",
    "Final Interview",
]

INTERVIEW_MODES = ["Online", "Offline"]

INTERVIEW_RESULTS = [
    "Pending",
    "Cleared",
    "Not Cleared",
    "On Hold",
    "Completed",
]

PREPARATION_CATEGORIES = [
    "Python Programming",
    "Java Programming",
    "Data Structures and Algorithms",
    "Database Management Systems",
    "Operating Systems",
    "Computer Networks",
    "Object-Oriented Programming",
    "SQL",
    "Aptitude",
    "Logical Reasoning",
    "Cloud Computing",
    "HR Interview Preparation",
]

PREPARATION_STATUSES = ["Not Started", "In Progress", "Completed"]

PRIORITY_LEVELS = ["Low", "Medium", "High"]

NOTE_CATEGORIES = [
    "Technical Questions",
    "HR Questions",
    "Company Research",
    "Interview Experience",
    "Important Concepts",
    "General Notes",
]


def get_db_path(app):
    """Return the absolute path to the SQLite database inside instance/."""
    os.makedirs(app.instance_path, exist_ok=True)
    return os.path.join(app.instance_path, "placement_tracker.db")


def get_connection(db_path):
    """Open a SQLite connection with Row factory and foreign keys enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # SQLite disables foreign key enforcement by default per connection.
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path):
    """Create all application tables if they do not already exist."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                job_role TEXT NOT NULL,
                location TEXT NOT NULL,
                job_type TEXT NOT NULL CHECK (job_type IN ('Internship', 'Full-time', 'Part-time')),
                package TEXT DEFAULT '',
                deadline TEXT DEFAULT '',
                eligibility TEXT DEFAULT '',
                description TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                job_role TEXT NOT NULL,
                application_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN (
                    'Interested', 'Applied', 'Online Assessment',
                    'Technical Interview', 'HR Interview',
                    'Selected', 'Rejected', 'Withdrawn'
                )),
                package TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                job_role TEXT NOT NULL,
                interview_round TEXT NOT NULL CHECK (interview_round IN (
                    'Online Assessment', 'Technical Round 1', 'Technical Round 2',
                    'HR Interview', 'Managerial Round', 'Final Interview'
                )),
                interview_date TEXT NOT NULL,
                interview_time TEXT NOT NULL,
                interview_mode TEXT NOT NULL CHECK (interview_mode IN ('Online', 'Offline')),
                meeting_link TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                result TEXT NOT NULL DEFAULT 'Pending' CHECK (result IN (
                    'Pending', 'Cleared', 'Not Cleared', 'On Hold', 'Completed'
                )),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS preparation_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Not Started' CHECK (
                    status IN ('Not Started', 'In Progress', 'Completed')
                ),
                priority TEXT NOT NULL DEFAULT 'Medium' CHECK (
                    priority IN ('Low', 'Medium', 'High')
                ),
                target_date TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL CHECK (category IN (
                    'Technical Questions', 'HR Questions', 'Company Research',
                    'Interview Experience', 'Important Concepts', 'General Notes'
                )),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Dashboard queries
# ---------------------------------------------------------------------------

def get_dashboard_data(conn):
    """Fetch all dynamic statistics and recent activity lists for the dashboard."""
    today_str = date.today().isoformat()

    total_companies = conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
    total_applications = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    selected_applications = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE status = 'Selected'"
    ).fetchone()[0]
    rejected_applications = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE status = 'Rejected'"
    ).fetchone()[0]

    upcoming_interviews_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM interviews
        WHERE result = 'Pending' AND interview_date >= ?
        """,
        (today_str,),
    ).fetchone()[0]

    prep_stats = conn.execute(
        """
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0) AS completed,
            COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress,
            COALESCE(SUM(CASE WHEN status = 'Not Started' THEN 1 ELSE 0 END), 0) AS not_started
        FROM preparation_topics
        """
    ).fetchone()

    prep_total = prep_stats["total"]
    prep_completed = prep_stats["completed"]
    prep_progress = round((prep_completed / prep_total) * 100) if prep_total > 0 else 0

    recent_companies = conn.execute(
        """
        SELECT *
        FROM companies
        ORDER BY created_at DESC, id DESC
        LIMIT 5
        """
    ).fetchall()

    recent_applications = conn.execute(
        """
        SELECT a.*, c.name AS company_name
        FROM applications a
        JOIN companies c ON a.company_id = c.id
        ORDER BY a.application_date DESC, a.id DESC
        LIMIT 5
        """
    ).fetchall()

    upcoming_interviews = conn.execute(
        """
        SELECT i.*, c.name AS company_name
        FROM interviews i
        JOIN companies c ON i.company_id = c.id
        WHERE i.result = 'Pending' AND i.interview_date >= ?
        ORDER BY i.interview_date ASC, i.interview_time ASC
        LIMIT 5
        """,
        (today_str,),
    ).fetchall()

    return {
        "stats": {
            "total_companies": total_companies,
            "total_applications": total_applications,
            "upcoming_interviews": upcoming_interviews_count,
            "selected_applications": selected_applications,
            "rejected_applications": rejected_applications,
            "prep_progress": prep_progress,
            "prep_total": prep_total,
            "prep_completed": prep_completed,
            "prep_in_progress": prep_stats["in_progress"],
            "prep_not_started": prep_stats["not_started"],
        },
        "recent_companies": recent_companies,
        "recent_applications": recent_applications,
        "upcoming_interviews": upcoming_interviews,
    }


# ---------------------------------------------------------------------------
# Companies CRUD
# ---------------------------------------------------------------------------

def get_companies(conn, search="", job_type=""):
    """Return all companies matching optional search query and job type filter."""
    query = "SELECT * FROM companies WHERE 1=1"
    params = []

    if search:
        like_term = f"%{search}%"
        query += (
            " AND (name LIKE ? OR job_role LIKE ? OR location LIKE ? "
            "OR description LIKE ? OR eligibility LIKE ?)"
        )
        params.extend([like_term, like_term, like_term, like_term, like_term])

    if job_type:
        query += " AND job_type = ?"
        params.append(job_type)

    query += " ORDER BY created_at DESC, id DESC"
    return conn.execute(query, params).fetchall()


def get_all_companies_simple(conn):
    """Return id, name, job_role, and package for dropdown menus."""
    return conn.execute(
        "SELECT id, name, job_role, package FROM companies ORDER BY name ASC"
    ).fetchall()


def get_company_by_id(conn, company_id):
    """Return a single company record or None."""
    return conn.execute(
        "SELECT * FROM companies WHERE id = ?", (company_id,)
    ).fetchone()


def create_company(conn, data):
    """Insert a new company record and return its id."""
    cursor = conn.execute(
        """
        INSERT INTO companies (
            name, job_role, location, job_type, package,
            deadline, eligibility, description, notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["name"],
            data["job_role"],
            data["location"],
            data["job_type"],
            data["package"],
            data["deadline"],
            data["eligibility"],
            data["description"],
            data["notes"],
        ),
    )
    conn.commit()
    return cursor.lastrowid


def update_company(conn, company_id, data):
    """Update an existing company record."""
    cursor = conn.execute(
        """
        UPDATE companies
        SET name = ?, job_role = ?, location = ?, job_type = ?,
            package = ?, deadline = ?, eligibility = ?, description = ?,
            notes = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["name"],
            data["job_role"],
            data["location"],
            data["job_type"],
            data["package"],
            data["deadline"],
            data["eligibility"],
            data["description"],
            data["notes"],
            company_id,
        ),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_company(conn, company_id):
    """Delete a company (cascades to related applications and interviews)."""
    cursor = conn.execute("DELETE FROM companies WHERE id = ?", (company_id,))
    conn.commit()
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Applications CRUD
# ---------------------------------------------------------------------------

def get_applications(conn, search="", status=""):
    """Return applications joined with company names, filtered by search/status."""
    query = """
        SELECT a.*, c.name AS company_name, c.location AS company_location
        FROM applications a
        JOIN companies c ON a.company_id = c.id
        WHERE 1=1
    """
    params = []

    if search:
        like_term = f"%{search}%"
        query += " AND (c.name LIKE ? OR a.job_role LIKE ? OR a.notes LIKE ?)"
        params.extend([like_term, like_term, like_term])

    if status:
        query += " AND a.status = ?"
        params.append(status)

    query += " ORDER BY a.application_date DESC, a.id DESC"
    return conn.execute(query, params).fetchall()


def get_applications_by_company(conn, company_id):
    """Return all applications associated with a specific company."""
    return conn.execute(
        """
        SELECT * FROM applications
        WHERE company_id = ?
        ORDER BY application_date DESC, id DESC
        """,
        (company_id,),
    ).fetchall()


def create_application(conn, data):
    """Insert a new job application."""
    cursor = conn.execute(
        """
        INSERT INTO applications (
            company_id, job_role, application_date, status, package, notes
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["company_id"],
            data["job_role"],
            data["application_date"],
            data["status"],
            data["package"],
            data["notes"],
        ),
    )
    conn.commit()
    return cursor.lastrowid


def update_application(conn, app_id, data):
    """Update an existing job application."""
    cursor = conn.execute(
        """
        UPDATE applications
        SET company_id = ?, job_role = ?, application_date = ?,
            status = ?, package = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["company_id"],
            data["job_role"],
            data["application_date"],
            data["status"],
            data["package"],
            data["notes"],
            app_id,
        ),
    )
    conn.commit()
    return cursor.rowcount > 0


def update_application_status(conn, app_id, status):
    """Update only the status of an existing job application."""
    cursor = conn.execute(
        """
        UPDATE applications
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (status, app_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_application(conn, app_id):
    """Delete a job application by id."""
    cursor = conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Interviews CRUD
# ---------------------------------------------------------------------------

def get_interviews(conn, search="", interview_round="", mode=""):
    """Return upcoming and completed interviews split cleanly."""
    today_str = date.today().isoformat()
    query = """
        SELECT i.*, c.name AS company_name
        FROM interviews i
        JOIN companies c ON i.company_id = c.id
        WHERE 1=1
    """
    params = []

    if search:
        like_term = f"%{search}%"
        query += " AND (c.name LIKE ? OR i.job_role LIKE ? OR i.notes LIKE ?)"
        params.extend([like_term, like_term, like_term])

    if interview_round:
        query += " AND i.interview_round = ?"
        params.append(interview_round)

    if mode:
        query += " AND i.interview_mode = ?"
        params.append(mode)

    query += " ORDER BY i.interview_date ASC, i.interview_time ASC"
    rows = conn.execute(query, params).fetchall()

    upcoming = []
    completed = []
    for row in rows:
        if row["result"] == "Pending" and row["interview_date"] >= today_str:
            upcoming.append(row)
        else:
            completed.append(row)

    # Show most recent completed interviews first
    completed.sort(key=lambda r: (r["interview_date"], r["interview_time"]), reverse=True)
    return upcoming, completed


def get_interviews_by_company(conn, company_id):
    """Return all interviews associated with a specific company."""
    return conn.execute(
        """
        SELECT * FROM interviews
        WHERE company_id = ?
        ORDER BY interview_date DESC, interview_time DESC
        """,
        (company_id,),
    ).fetchall()


def create_interview(conn, data):
    """Schedule a new interview."""
    cursor = conn.execute(
        """
        INSERT INTO interviews (
            company_id, job_role, interview_round, interview_date,
            interview_time, interview_mode, meeting_link, notes, result
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["company_id"],
            data["job_role"],
            data["interview_round"],
            data["interview_date"],
            data["interview_time"],
            data["interview_mode"],
            data["meeting_link"],
            data["notes"],
            data["result"],
        ),
    )
    conn.commit()
    return cursor.lastrowid


def update_interview(conn, interview_id, data):
    """Update an existing interview."""
    cursor = conn.execute(
        """
        UPDATE interviews
        SET company_id = ?, job_role = ?, interview_round = ?,
            interview_date = ?, interview_time = ?, interview_mode = ?,
            meeting_link = ?, notes = ?, result = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["company_id"],
            data["job_role"],
            data["interview_round"],
            data["interview_date"],
            data["interview_time"],
            data["interview_mode"],
            data["meeting_link"],
            data["notes"],
            data["result"],
            interview_id,
        ),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_interview(conn, interview_id):
    """Delete an interview by id."""
    cursor = conn.execute("DELETE FROM interviews WHERE id = ?", (interview_id,))
    conn.commit()
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Preparation Topics CRUD
# ---------------------------------------------------------------------------

def get_preparation_topics(conn, search="", category="", status="", priority=""):
    """Return filtered preparation topics plus overall progress metrics."""
    query = "SELECT * FROM preparation_topics WHERE 1=1"
    params = []

    if search:
        like_term = f"%{search}%"
        query += " AND (title LIKE ? OR category LIKE ? OR notes LIKE ?)"
        params.extend([like_term, like_term, like_term])

    if category:
        query += " AND category = ?"
        params.append(category)

    if status:
        query += " AND status = ?"
        params.append(status)

    if priority:
        query += " AND priority = ?"
        params.append(priority)

    query += """
        ORDER BY
            CASE status
                WHEN 'In Progress' THEN 1
                WHEN 'Not Started' THEN 2
                WHEN 'Completed' THEN 3
            END,
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
            END,
            id DESC
    """
    topics = conn.execute(query, params).fetchall()

    # Overall progress is always calculated across all topics in the database
    summary = conn.execute(
        """
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0) AS completed,
            COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress,
            COALESCE(SUM(CASE WHEN status = 'Not Started' THEN 1 ELSE 0 END), 0) AS not_started
        FROM preparation_topics
        """
    ).fetchone()

    total = summary["total"]
    completed = summary["completed"]
    progress = round((completed / total) * 100) if total > 0 else 0

    return topics, {
        "total": total,
        "completed": completed,
        "in_progress": summary["in_progress"],
        "not_started": summary["not_started"],
        "progress": progress,
    }


def create_preparation_topic(conn, data):
    """Insert a new preparation topic."""
    cursor = conn.execute(
        """
        INSERT INTO preparation_topics (
            category, title, status, priority, target_date, notes
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["category"],
            data["title"],
            data["status"],
            data["priority"],
            data["target_date"],
            data["notes"],
        ),
    )
    conn.commit()
    return cursor.lastrowid


def update_preparation_topic(conn, topic_id, data):
    """Update an existing preparation topic."""
    cursor = conn.execute(
        """
        UPDATE preparation_topics
        SET category = ?, title = ?, status = ?, priority = ?,
            target_date = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["category"],
            data["title"],
            data["status"],
            data["priority"],
            data["target_date"],
            data["notes"],
            topic_id,
        ),
    )
    conn.commit()
    return cursor.rowcount > 0


def update_preparation_status(conn, topic_id, status):
    """Update only the status of a preparation topic."""
    cursor = conn.execute(
        """
        UPDATE preparation_topics
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (status, topic_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_preparation_topic(conn, topic_id):
    """Delete a preparation topic by id."""
    cursor = conn.execute(
        "DELETE FROM preparation_topics WHERE id = ?", (topic_id,)
    )
    conn.commit()
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Notes CRUD
# ---------------------------------------------------------------------------

def get_notes(conn, search="", category=""):
    """Return saved notes matching optional search and category filter."""
    query = "SELECT * FROM notes WHERE 1=1"
    params = []

    if search:
        like_term = f"%{search}%"
        query += " AND (title LIKE ? OR content LIKE ?)"
        params.extend([like_term, like_term])

    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY updated_at DESC, id DESC"
    return conn.execute(query, params).fetchall()


def create_note(conn, data):
    """Create a new interview note."""
    cursor = conn.execute(
        """
        INSERT INTO notes (title, category, content)
        VALUES (?, ?, ?)
        """,
        (data["title"], data["category"], data["content"]),
    )
    conn.commit()
    return cursor.lastrowid


def update_note(conn, note_id, data):
    """Update an existing interview note and refresh updated_at."""
    cursor = conn.execute(
        """
        UPDATE notes
        SET title = ?, category = ?, content = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (data["title"], data["category"], data["content"], note_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_note(conn, note_id):
    """Delete an interview note by id."""
    cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    return cursor.rowcount > 0

