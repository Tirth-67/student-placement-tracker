# Student Placement Tracker

![Student Placement Tracker Banner](docs/images/hero-banner.jpg)

A clean, free, and local web application built with **Python Flask** and **SQLite** that helps students organize their entire job and campus placement journey in one place. No paid services, API keys, or subscriptions are required—your data stays privately on your own computer.

**Project Link:** https://github.com/Tirth-67/student-placement-tracker

---

## Preview

### Day Mode & Application Tracker
![Day Mode Dashboard Preview](docs/images/dashboard-day-mode.jpg)
*Light mode dashboard displaying placement totals, preparation progress, and color-coded application statuses.*

### Night Mode & Pacman AI
![Night Mode and Pacman AI Preview](docs/images/night-mode-pacman-ai.jpg)
*Dark mode workspace featuring the built-in **Pacman AI** helper with an animated Pac-Man response track.*

---

## Why This Project?

Preparing for placements often means juggling spreadsheets for companies, sticky notes for interview dates, and separate documents for study topics. **Student Placement Tracker** brings all of those together into a single, easy-to-use dashboard so you never miss a deadline or interview round.

---

## Key Features

- **Live Dashboard:** Automatically calculates and displays total tracked companies, total applications, upcoming interviews, selected offers, rejections, and overall preparation progress.
- **Company Management:** Save target companies with job role, location, job type (`Internship`, `Full-time`, `Part-time`), package or stipend, application deadline, eligibility criteria, description, and notes. Includes search, filtering, and a dedicated company details page.
- **Job Application Tracker:** Link applications to companies and track 8 stages (`Interested`, `Applied`, `Online Assessment`, `Technical Interview`, `HR Interview`, `Selected`, `Rejected`, `Withdrawn`) with color-coded badges and quick inline status updates.
- **Interview Scheduler:** Schedule interviews across 6 rounds (`Online Assessment`, `Technical Round 1`, `Technical Round 2`, `HR Interview`, `Managerial Round`, `Final Interview`) with `Online` / `Offline` mode, meeting links, notes, and results. Automatically separates upcoming and past interviews.
- **Placement Preparation Tracker:** Track study topics across 12 categories (Python, Java, DSA, DBMS, OS, Computer Networks, OOP, SQL, Aptitude, Logical Reasoning, Cloud Computing, and HR Prep) with priorities (`Low`, `Medium`, `High`), target dates, and a live progress bar.
- **Interview Notes:** Create, read, edit, search, and organize notes under 6 categories (`Technical Questions`, `HR Questions`, `Company Research`, `Interview Experience`, `Important Concepts`, `General Notes`).
- **Day & Night Mode + Animations:** Switch smoothly between warm light mode and midnight-navy dark mode, with your theme choice saved automatically.
- **Pacman AI Guide:** Built-in local helper that explains how each page works and shows a live summary of your saved progress.

---

## Technology Stack

- **Backend:** Python 3.13, Flask 3.1.3, Jinja2 templates
- **Database:** SQLite (`instance/placement_tracker.db` — created automatically on first run)
- **Frontend:** HTML5, CSS3, and JavaScript (no paid templates or external libraries)

---

## Project Structure

```text
student-placement-tracker/
├── app.py              # Main Flask server, routes, and form validation
├── assistant.py        # Built-in Pacman AI helper
├── database.py         # SQLite database tables and queries
├── requirements.txt    # Required Python packages
├── templates/          # HTML pages for every section
├── static/             # CSS styles and JavaScript interactions
└── docs/images/        # Showcase images used in this README
```

---

## How to Run Locally

1. Open the project folder (`student-placement-tracker`) in your terminal.
2. Activate your virtual environment (if you use one) and install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the Flask server:
   ```bash
   python app.py
   ```
4. Open your browser and visit:
   **http://127.0.0.1:5000**

---

## How Your Data Is Saved

- On the first run, the app automatically creates a local SQLite database at `instance/placement_tracker.db` with 5 connected tables (`companies`, `applications`, `interviews`, `preparation_topics`, and `notes`).
- All records are saved permanently on your computer, so restarting the server will not erase your data.
- Forms validate inputs before saving, and every delete action asks for confirmation first.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
