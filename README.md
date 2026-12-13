# Student Placement Tracker

![Student Placement Tracker Banner](docs/images/hero-banner.jpg)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Pacman AI](https://img.shields.io/badge/Pacman%20AI-Built--In-FACC15?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)

A free, local-first web app built with **Python Flask** and **SQLite** to organize your entire placement journey in one clean dashboard—no paid APIs, keys, or subscriptions required.

---

## Preview

### Day Mode & Application Tracker
![Day Mode Dashboard Preview](docs/images/dashboard-day-mode.jpg)
*Clean Day Mode dashboard with live placement metrics, preparation progress, and color-coded application statuses.*

### Night Mode & Pacman AI
![Night Mode and Pacman AI Preview](docs/images/night-mode-pacman-ai.jpg)
*Midnight-navy Night Mode featuring the built-in **Pacman AI** helper with an animated Pac-Man response track.*

---

## Features

| Section | What You Can Do |
| :--- | :--- |
| **Dashboard** | View live totals for companies, applications, upcoming interviews, offers, rejections, and prep progress. |
| **Companies** | Add, edit, search, filter (`Internship`, `Full-time`, `Part-time`), and view full company profiles. |
| **Applications** | Track 8 stages from `Interested` to `Selected` / `Rejected` with quick inline status updates. |
| **Interviews** | Schedule 6 interview rounds (`Online` / `Offline`), save meeting links, and separate upcoming vs. past rounds. |
| **Preparation** | Manage topics across 12 CS & aptitude categories with priorities, target dates, and live progress %. |
| **Interview Notes** | Save, view, edit, search, and categorize technical, HR, and company research notes. |
| **Pacman AI & UI** | Ask the local rule-based Pacman assistant for help or live stats, and switch smoothly between Day & Night Mode. |

---

## Tech Stack

- **Backend:** Python 3.13, Flask 3.1.3, Jinja2
- **Database:** SQLite (`instance/placement_tracker.db`, initialized automatically with foreign keys)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (zero external CDNs or paid assets)
- **Security:** CSRF token protection on all forms/API requests and parameterized SQL queries

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Tirth-67/student-placement-tracker.git
cd student-placement-tracker
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## Project Structure

```text
student-placement-tracker/
├── app.py              # Flask routes, validation, and CSRF protection
├── assistant.py        # Local rule-based Pacman AI helper
├── database.py         # SQLite setup and parameterized queries (5 tables)
├── requirements.txt    # Python dependencies
├── templates/          # Jinja2 HTML pages
├── static/             # CSS styles and Vanilla JS
└── docs/images/        # README preview images
```

---

## License

Licensed under the [MIT License](LICENSE).
