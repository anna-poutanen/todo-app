# Project Charter: Web-Based To-Do App

**Project name:** Web-Accessible To-Do App  
**Repository:** `To-Do-App` (project_team_5)  
**Date:** 2025-10-28  

---

## 1. Purpose
This project extends the existing To-Do application into a **web-based multi-user app** with a database backend and enhanced task management features. The goal is a lightweight, reliable, and testable system that demonstrates core CRUD operations (add, update, delete, next, today, tomorrow) scoped per user, plus three high-value enhancements:  
- `priority` field (low/medium/high)  
- `tags` (comma-separated tags with filter)  
- `text search` over task descriptions  

The system will follow a **modular MVC architecture**, using a **Flask (Python) backend** and **mySQL** database, with automated testing, logging, and full documentation.

---

## 2. Objectives
- Implement core functions in the web app: `add()`, `update()`, `delete()`, `next()`, `today()`, `tomorrow()`.  
- Add enhancements:  
  - `priority` per task  
  - `tags` with filtering  
  - `search(query)` over task descriptions  
- Create a responsive web UI using HTML, CSS, and JavaScript (or React).  
- Provide optional export of tasks as CSV.  
- Implement structured logging and automated tests.  
- Follow Scrum-style GitLab workflow (issues, branches, MRs) and produce required docs and demo.

---

## 3. Scope

### In scope
- Core CRUD + enhancements listed above.  
- Web UI: task list view, task details, filters, and search interface.  
- Backend API in Flask with SQLite/PostgreSQL.  
- Unit tests (pytest), integration tests, and coverage reports.  
- Logging to console and `todo.log`.  
- Documentation: user stories, use cases, domain model, test plan/report, user manual, and project charter.

### Out of scope (v1.0)
- Full authentication or OAuth.  
- Cloud sync or push notifications.  
- Mobile or desktop native versions.

---

## 4. Success Criteria
- All core and enhancement features implemented and tested.  
- Fully functional web app deployable on local and hosted environments (e.g., Railway, Render, or Heroku).  
- Test coverage ≥ 70% for `src/`.  
- Complete documentation in `docs/` and demo video provided.  
- Final MR `issue-2-todo → main` assigned to `d3feng`, approved, tagged `v1.0`.


---

## 5. Database & Schema (high level)
Primary table `tasks` (per-user):

| Field | Type | Description |
|-------|------|-------------|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | Unique ID |
| task | TEXT NOT NULL | Task description |
| status | TEXT DEFAULT 'pending' | pending/completed |
| userid | TEXT NOT NULL | Associated user |
| priority | TEXT CHECK(priority IN ('low','medium','high')) DEFAULT 'medium' | Priority level |
| tags | TEXT | Comma-separated |
| due_date | DATE | Optional due date |
| created_at | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | Created time |

Indexes on: `userid`, `status`, `created_at`.

---


## 6. Branching & Merge Strategy
- Integration branch: `issue-2-todo`  
- Feature branches: `issue-5-delete`, `issue-4-update`, etc.  
- Each feature branch includes ≥2 commits (code + tests).  
- Merge requests: `feature → issue-2-todo` reviewed by assigned reviewer.  
- Final MR: `issue-2-todo → main`.

---

## 7. Appendix: Repo Layout & Quick Commands
To-Do-App/
│
├── src/
│ ├── todo_backend.py
│ ├── templates/
│ ├── static/
│ ├── routes/
│ └── utils/
│
├── tests/
│ ├── test_todo_backend.py
│ └── conftest.py
│
├── docs/
│ ├── charter.md
│ ├── test_plan.md
│ ├── test_report.md
│ └── requirements.md
│
└── todo.log