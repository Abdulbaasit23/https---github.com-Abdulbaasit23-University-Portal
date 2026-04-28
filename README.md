# Centralized University Portal

A complete Django-based university portal generated from the supplied thesis draft.

## Features
- Custom user model with role-based access: Student, Lecturer, Administrator
- Course registration with capacity checking
- Grade management
- Course materials upload (PDF and DOCX only)
- Announcements per course
- Timetable view
- Admin CRUD pages for users and courses
- Responsive Bootstrap-based UI
- Unit tests for key workflows

## Tech Stack
- Python 3.11+
- Django 5
- SQLite by default
- PostgreSQL-ready via environment variables

## Quick Start
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_data
python manage.py runserver
```

Open: http://127.0.0.1:8000/

## Demo Accounts
After `seed_demo_data`, use:
- admin@university.local / AdminPass123!
- lecturer@university.local / LecturerPass123!
- student@university.local / StudentPass123!

## Project Structure
- `config/` Django settings and root URLs
- `portal/` main application with models, forms, views, templates, tests, and seed command

## Notes
- Default database is SQLite for fast startup in VS Code.
- You can switch to PostgreSQL by editing `.env`.
- Uploaded materials are restricted to PDF and DOCX.
