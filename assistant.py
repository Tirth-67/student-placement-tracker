"""
Local Rule-Based & Data-Aware Support Assistant for Student Placement Tracker.

This module requires NO paid APIs, NO API keys, and NO internet connection.
It helps students understand how to use every feature of the website and can
summarize their live SQLite placement statistics on demand.
"""

import re

from flask import url_for

import database as db


def _normalize(text):
    """Lowercase and clean user message for reliable keyword matching."""
    return " ".join((text or "").lower().strip().split())


def _has_term(msg, terms):
    """Return True if any keyword/phrase appears as a whole word/phrase."""
    return any(re.search(rf"\b{re.escape(term)}\b", msg) for term in terms)


def build_assistant_reply(user_message, current_page, conn):
    """
    Generate a helpful, accurate response and suggested follow-up prompts.

    Returns a dictionary:
        {
            "reply": str,
            "suggestions": list[str],
            "action_label": str | None,
            "action_url": str | None,
        }
    """
    msg = _normalize(user_message)
    page = (current_page or "dashboard").lower()

    # Fetch live summary from SQLite so answers stay accurate
    dash = db.get_dashboard_data(conn)
    stats = dash["stats"]

    # 1. Greetings
    if _has_term(msg, ("hello", "hi", "hey", "good morning", "good evening")):
        return {
            "reply": (
                "Waka-waka! I'm **Pacman AI**, your arcade guide for the Student Placement Tracker. "
                "Ask me how any page works or check your live progress!\n\n"
                f"Right now you have {stats['total_companies']} companies tracked, "
                f"{stats['total_applications']} applications, and "
                f"{stats['upcoming_interviews']} upcoming interviews."
            ),
            "suggestions": [
                "Explain this page",
                "Show my current summary",
                "How do I add an application?",
                "How does Night Mode work?",
            ],
            "action_label": None,
            "action_url": None,
        }

    # 2. Live status / summary / stats
    if _has_term(
        msg,
        ("summary", "my status", "my progress", "how many", "stats", "overview", "my data"),
    ):
        next_iv = dash["upcoming_interviews"][0] if dash["upcoming_interviews"] else None
        next_iv_text = (
            f"\n• Next Interview: {next_iv['company_name']} ({next_iv['interview_round']}) on {next_iv['interview_date']} at {next_iv['interview_time']}"
            if next_iv
            else "\n• Next Interview: None scheduled right now."
        )
        return {
            "reply": (
                "Here is your live placement snapshot from SQLite:\n"
                f"• Companies Tracked: {stats['total_companies']}\n"
                f"• Total Applications: {stats['total_applications']}\n"
                f"• Selected: {stats['selected_applications']} | Rejected: {stats['rejected_applications']}\n"
                f"• Upcoming Interviews: {stats['upcoming_interviews']}\n"
                f"• Preparation Progress: {stats['prep_progress']}% "
                f"({stats['prep_completed']} of {stats['prep_total']} topics completed)"
                f"{next_iv_text}"
            ),
            "suggestions": [
                "How is preparation % calculated?",
                "How do I schedule an interview?",
                "Explain this page",
            ],
            "action_label": "Open Dashboard",
            "action_url": url_for("dashboard"),
        }

    # 3. Explain current page
    if _has_term(msg, ("this page", "current page", "where am i", "what can i do here")):
        page_guides = {
            "dashboard": (
                "You are on the **Dashboard**. It gives you a live overview of your placement journey:\n"
                "1. Six KPI cards (Companies, Applications, Upcoming Interviews, Selected, Rejected, Prep %).\n"
                "2. Preparation Progress Indicator bar.\n"
                "3. Upcoming Interviews table with quick meeting links.\n"
                "4. Recent Applications and Recently Added Companies.\n"
                "Every number updates automatically whenever you add, edit, or delete records."
            ),
            "companies": (
                "You are on **Company Management**. Use '+ Add Company' to save target companies "
                "(role, location, Internship/Full-time/Part-time, package, deadline, eligibility, description, notes). "
                "Click any company name to view its full profile along with linked applications and interviews."
            ),
            "applications": (
                "You are on the **Job Application Tracker**. Each application connects to a company you added first. "
                "You can track 8 stages from Interested to Selected/Rejected/Withdrawn, and change statuses directly "
                "from the Quick Status dropdown in the table!"
            ),
            "interviews": (
                "You are on the **Interview Tracker**. Schedule rounds (Online Assessment, Technical Rounds, HR, Managerial, Final) "
                "with date, time, Online/Offline mode, and meeting links. Pending future interviews appear under Upcoming, "
                "while past or completed rounds move to Completed & Past Interviews."
            ),
            "preparation": (
                "You are on the **Preparation Tracker**. Add study topics across 12 placement categories, set priorities "
                "(Low/Medium/High) and target dates, and mark topics Not Started, In Progress, or Completed. "
                "Your overall readiness percentage updates automatically!"
            ),
            "notes": (
                "You are on **Interview Notes**. Save Technical Questions, HR Questions, Company Research, Interview Experiences, "
                "Important Concepts, or General Notes. Click 'View' on any card to read the full note cleanly."
            ),
        }
        return {
            "reply": page_guides.get(page, page_guides["dashboard"]),
            "suggestions": [
                "Show my current summary",
                "How do I add a company?",
                "How do I delete or edit safely?",
            ],
            "action_label": None,
            "action_url": None,
        }

    # 4. Companies help
    if _has_term(msg, ("company", "companies", "eligibility", "deadline", "package", "stipend")):
        return {
            "reply": (
                "How **Companies** work:\n"
                "1. Open the Companies page from the left sidebar and click '+ Add Company'.\n"
                "2. Required fields: Company Name, Job Role, Location, and Job Type (Internship, Full-time, Part-time).\n"
                "3. Optional fields: Package/Stipend, Application Deadline, Eligibility Criteria, Description, and Notes.\n"
                "4. Tip: Add companies first—your Job Applications and Interviews link directly to them!\n"
                "⚠️ Note: Deleting a company also removes applications and interviews linked to it."
            ),
            "suggestions": [
                "How do I add an application?",
                "Show my current summary",
                "Explain this page",
            ],
            "action_label": "Go to Companies",
            "action_url": url_for("companies"),
        }

    # 5. Applications help
    if _has_term(msg, ("application", "applications", "apply", "status", "selected", "rejected", "withdrawn")):
        return {
            "reply": (
                "How **Job Applications** work:\n"
                "1. Make sure the company is added in the Companies section first.\n"
                "2. On the Applications page, click '+ Add Application' and pick the company—Job Role and Package auto-fill for convenience.\n"
                "3. Track 8 statuses: Interested, Applied, Online Assessment, Technical Interview, HR Interview, Selected, Rejected, Withdrawn.\n"
                "4. Tip: Use the 'Quick Status' dropdown directly in the table row to update status in one click!"
            ),
            "suggestions": [
                "How do I schedule an interview?",
                "Show my current summary",
                "How do I search and filter?",
            ],
            "action_label": "Go to Applications",
            "action_url": url_for("applications"),
        }

    # 6. Interviews help
    if _has_term(msg, ("interview", "interviews", "round", "meeting", "link", "online", "offline", "upcoming")):
        return {
            "reply": (
                "How **Interview Management** works:\n"
                "1. Go to Interviews and click '+ Schedule Interview'.\n"
                "2. Pick a Company, Round (Online Assessment, Technical Round 1/2, HR, Managerial, Final), Date, Time, and Mode (Online/Offline).\n"
                "3. If Online, paste a valid meeting link starting with `http://` or `https://`.\n"
                "4. Interviews with result 'Pending' and today/future dates appear in Upcoming Interviews (and on the Dashboard!). "
                "Once you update the result (Cleared, Not Cleared, On Hold, Completed), they move to Completed & Past Interviews."
            ),
            "suggestions": [
                "Where do I save interview questions?",
                "Show my current summary",
                "How do I add an application?",
            ],
            "action_label": "Go to Interviews",
            "action_url": url_for("interviews"),
        }

    # 7. Preparation help
    if _has_term(msg, ("prep", "preparation", "study", "topic", "dsa", "python", "java", "sql", "progress", "percentage")):
        return {
            "reply": (
                "How the **Preparation Tracker** works:\n"
                "1. Open Preparation and click '+ Add Topic'.\n"
                "2. Choose from 12 core categories (Python, Java, DSA, DBMS, OS, Computer Networks, OOP, SQL, Aptitude, Logical Reasoning, Cloud Computing, HR Prep).\n"
                "3. Set Priority (High/Medium/Low), an optional Target Date, and personal study notes.\n"
                "4. Your Preparation Progress % is calculated live as: (Completed Topics ÷ Total Topics) × 100.\n"
                f"Currently: {stats['prep_completed']} completed out of {stats['prep_total']} total ({stats['prep_progress']}%)."
            ),
            "suggestions": [
                "How do interview notes work?",
                "Show my current summary",
                "Explain this page",
            ],
            "action_label": "Go to Preparation",
            "action_url": url_for("preparation"),
        }

    # 8. Notes help
    if _has_term(msg, ("note", "notes", "question", "star", "research", "experience")):
        return {
            "reply": (
                "How **Interview Notes** work:\n"
                "1. Go to Interview Notes and click '+ Create Note'.\n"
                "2. Categorize notes under Technical Questions, HR Questions, Company Research, Interview Experience, Important Concepts, or General Notes.\n"
                "3. Click 'View' on any card to open a clean reader view, or 'Edit' to update it (the Updated Date refreshes automatically)."
            ),
            "suggestions": [
                "How do I search and filter?",
                "How does Night Mode work?",
                "Show my current summary",
            ],
            "action_label": "Go to Notes",
            "action_url": url_for("notes"),
        }

    # 9. Night mode / theme / animations
    if _has_term(msg, ("night", "dark", "theme", "light", "mode", "color", "colors", "animation", "animations")):
        return {
            "reply": (
                "Switching **Day & Night Mode**:\n"
                "• Click the **Night Mode / Day Mode** toggle button at the bottom of the left sidebar (or in the top mobile bar on smaller screens).\n"
                "• Your choice is saved automatically in your browser so every page stays in your chosen theme.\n"
                "• Screens and modals also animate smoothly as you navigate through the app!"
            ),
            "suggestions": [
                "Explain this page",
                "Where is my data stored?",
                "Show my current summary",
            ],
            "action_label": None,
            "action_url": None,
        }

    # 10. Search, filter, edit, delete
    if _has_term(msg, ("search", "filter", "find", "edit", "delete", "remove")):
        return {
            "reply": (
                "Searching, Editing & Deleting:\n"
                "• **Search & Filter:** Every main page has a filter bar at the top. Type keywords and/or pick a category/status, then click Search/Filter. Click 'Reset' to view everything again.\n"
                "• **Edit:** Click the 'Edit' button on any row or card to update fields in a pop-up modal.\n"
                "• **Delete:** Click 'Delete' and confirm in the pop-up dialog so nothing is erased by mistake."
            ),
            "suggestions": [
                "Where is my data stored?",
                "Show my current summary",
                "Explain this page",
            ],
            "action_label": None,
            "action_url": None,
        }

    # 11. Database, offline, privacy, beginner questions
    if _has_term(msg, ("database", "sqlite", "save", "saved", "data", "offline", "safe", "security", "csrf")):
        return {
            "reply": (
                "How your data is stored & protected:\n"
                "• Everything you enter is saved permanently on your computer inside `instance/placement_tracker.db` (SQLite).\n"
                "• Restarting the Flask server will NOT erase your records.\n"
                "• No internet connection, paid API, or external account is required.\n"
                "• Every form uses CSRF security tokens and parameterized SQL queries to keep your local app safe."
            ),
            "suggestions": [
                "Show my current summary",
                "Explain this page",
                "How do I add a company?",
            ],
            "action_label": None,
            "action_url": None,
        }

    # Default helpful fallback
    return {
        "reply": (
            "Waka-waka! I'm **Pacman AI** and I'm here to make this website super easy to use. "
            "Try asking about:\n"
            "• **Companies, Applications, or Interviews** (how to add, link, or update statuses)\n"
            "• **Preparation & Notes** (progress calculation, categories, reading notes)\n"
            "• **Your Live Summary** (your current counts and upcoming interviews)\n"
            "• **Night Mode & Database** (themes, animations, and where your data is saved)"
        ),
        "suggestions": [
            "Explain this page",
            "Show my current summary",
            "How do I add a company?",
            "How does Night Mode work?",
        ],
        "action_label": None,
        "action_url": None,
    }
