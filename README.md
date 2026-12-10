# Student Placement Tracker

![Student Placement Tracker Banner](docs/images/hero-banner.jpg)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Pacman AI](https://img.shields.io/badge/Pacman%20AI-Built--In-FACC15?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)

A modern, zero-budget, local-first web application built with **Python Flask** and **SQLite** to help students organize their entire campus and off-campus placement journey from one clean SaaS-style workspace.

No paid APIs, no external database hosting, no API keys, and no subscriptions—everything runs privately on your own machine at `http://127.0.0.1:5000`.

---

## Table of Contents

- [Visual Preview](#visual-preview)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Database Architecture](#database-architecture)
- [Security Practices](#security-practices)
- [License](#license)

---

## Visual Preview

### Day Mode & Application Pipeline
![Day Mode Dashboard Preview](docs/images/dashboard-day-mode.jpg)
*Warm ambient Day Mode workspace featuring live KPI metrics, preparation progress tracking, and color-coded application statuses.*

### Night Mode & Pacman AI Assistant
![Night Mode and Pacman AI Preview](docs/images/night-mode-pacman-ai.jpg)
*Midnight-navy Night Mode paired with the built-in **Pacman AI** arcade guide and animated pellet-chomping response lane.*

---

## Project Objectives

- Centralize target companies, job applications, interview schedules, preparation progress, and study notes in one persistent workspace.
- Provide a **100% free, offline-capable** placement productivity tool powered by Flask and SQLite.
- Maintain clean, modular, well-commented code so beginners can easily read, learn, and extend it.

---

## Key Features

### 1. Dynamic Placement Dashboard
- Live KPI cards powered directly by SQLite: **Total Companies Tracked**, **Total Applications**, **Upcoming Interviews**, **Selected Applications**, **Rejected Applications**, and **Preparation Progress %**.
- Visual preparation progress indicator bar with status breakdown (`Completed`, `In Progress`, `Not Started`).
- Prominent **Upcoming Interviews** panel with one-click meeting links, plus **Recent Applications** and **Recently Added Companies**.

### 2. Company Management
- Add, edit, view details, search, filter by job type (`Internship`, `Full-time`, `Part-time`), and delete target companies.
- Stores role, location, package/stipend, application deadline, eligibility criteria, company description, and personal notes.
- Dedicated company profile page (`/companies/<id>`) showing all linked applications and interviews.

### 3. Job Application Tracker
- Link applications directly to tracked companies (auto-fills job role and package when creating a new application).
- Track 8 distinct pipeline stages with color-coded badges:
  `Interested` · `Applied` · `Online Assessment` · `Technical Interview` · `HR Interview` · `Selected` · `Rejected` · `Withdrawn`
- Includes quick inline status updates directly inside the table, search, and status filtering.

### 4. Interview Tracker
- Schedule and manage interviews across 6 rounds:
  `Online Assessment` · `Technical Round 1` · `Technical Round 2` · `HR Interview` · `Managerial Round` · `Final Interview`
- Supports `Online` / `Offline` modes, validated meeting URLs (`http://` / `https://`), notes, and results (`Pending`, `Cleared`, `Not Cleared`, `On Hold`, `Completed`).
- Automatically separates **Upcoming Interviews** from **Completed & Past Interviews**.

### 5. Placement Preparation Tracker
- Organize study topics across **12 core placement categories**:
  Python Programming, Java Programming, Data Structures and Algorithms, Database Management Systems, Operating Systems, Computer Networks, Object-Oriented Programming, SQL, Aptitude, Logical Reasoning, Cloud Computing, and HR Interview Preparation.
- Supports priorities (`Low`, `Medium`, `High`), target completion dates, study notes, and quick status updates (`Not Started`, `In Progress`, `Completed`) with live percentage calculation.

### 6. Interview Notes
- Create, read in a clean viewer modal, edit, search, and categorize notes (`Technical Questions`, `HR Questions`, `Company Research`, `Interview Experience`, `Important Concepts`, `General Notes`) with automatic created/updated timestamps.

### 7. Built-in Pacman AI, Night Mode & Smooth Animations
- **Pacman AI (`assistant.py` + `/api/assistant`):** A local, zero-API support assistant with a custom Pac-Man logo and an animated 60fps Pac-Man pellet-chomping lane while preparing answers. Explains any page and reads your live SQLite progress.
- **Day & Night Mode:** Warm AI-inspired ambient gradient background with a sidebar/mobile theme toggle persisted via `localStorage` (no flash between page loads).
- **Screen & UI Transitions:** Smooth page entrance/exit transitions, staggered dashboard card animations, and modal animations with `prefers-reduced-motion` support.

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.13, Flask 3.1.3 |
| **Database** | SQLite (`sqlite3` built into Python) |
| **Templating** | Jinja2 |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Icons & Visuals** | Inline SVGs & GPU-accelerated CSS animations (zero paid assets or CDNs) |

---

## Project Structure

```text
student-placement-tracker/
│
├── app.py                   # Flask app config, routes, validation, CSRF, error handlers
├── assistant.py             # Local rule-based & live-data-aware Pacman AI assistant
├── database.py              # SQLite schema initialization & parameterized CRUD queries
├── requirements.txt         # Minimal Python package dependencies
├── LICENSE                  # MIT License
├── README.md                # Project documentation
├── .gitignore               # Excludes .venv/, instance/, __pycache__/, and OS files
│
├── docs/
│   └── images/              # README banner and UI/Pacman AI showcase images
│
├── templates/
│   ├── base.html            # Sidebar layout, theme toggle, flash alerts, Pacman AI widget
│   ├── dashboard.html       # Main dashboard with dynamic SQLite metrics
│   ├── companies.html       # Company listing, search, filter, and add/edit modal
│   ├── company_detail.html  # Detailed company profile with linked applications & interviews
│   ├── applications.html    # Job application tracker with inline status updates
│   ├── interviews.html      # Upcoming and completed interview tracker
│   ├── preparation.html     # Preparation topics and dynamic completion bar
│   ├── notes.html           # Interview notes cards and reader modal
│   └── error.html           # User-friendly HTTP error page (400, 403, 404, 500)
│
└── static/
    ├── css/
    │   └── style.css        # Responsive SaaS theme, Night Mode, ambient & Pacman animations
    └── js/
        └── main.js          # Modals, mobile drawer, theme toggle, transitions, Pacman AI chat
```

> **Note:** On first run, Flask automatically creates an `instance/` folder containing `placement_tracker.db` and `.secret_key`. Both are excluded from Git via `.gitignore` so your personal placement data stays private on your machine.

---

## Getting Started

### Prerequisites
- Python **3.10+** (tested on **Python 3.13.17**)
- `pip` (included with Python)

### 1. Clone the repository
```bash
git clone https://github.com/Tirth-67/student-placement-tracker.git
cd student-placement-tracker
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Flask application
```bash
python app.py
```

### 5. Open in your browser
Visit: **http://127.0.0.1:5000**

---

## Database Architecture

`database.init_db()` automatically initializes `instance/placement_tracker.db` on startup with `PRAGMA foreign_keys = ON` and 5 relational tables:

| Table | Purpose | Relationships |
| :--- | :--- | :--- |
| `companies` | Target companies, roles, packages, deadlines, eligibility | Parent entity |
| `applications` | Job application statuses, dates, packages, notes | `company_id → companies(id)` (`ON DELETE CASCADE`) |
| `interviews` | Scheduled rounds, dates/times, modes, links, results | `company_id → companies(id)` (`ON DELETE CASCADE`) |
| `preparation_topics` | Study topics across 12 categories, priorities, progress | Standalone |
| `notes` | Categorized interview notes and timestamps | Standalone |

---

## Security Practices

- **CSRF Protection:** Every `POST` form and `/api/assistant` request validates a session-bound CSRF token (`hmac.compare_digest`).
- **SQL Injection Prevention:** All SQLite queries in `database.py` use parameterized `?` placeholders.
- **Input & URL Validation:** Validates required fields, allowed status/category enums, date/time formats, and restricts interview meeting links to `http://` or `https://`.
- **XSS Protection:** Jinja2 auto-escaping is enabled for all templates, and dynamic JS chat messages render via DOM text nodes rather than raw HTML.

---

## License

This project is open-source and licensed under the [MIT License](LICENSE).
