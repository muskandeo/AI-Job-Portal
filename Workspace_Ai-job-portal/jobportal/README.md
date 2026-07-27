# 🤖 AI Job Portal (Django)

A Django-based **AI Job Portal** with recruiter and candidate modules for job posting, resume uploads, role-based dashboards, and a built-in **AI skill-matching engine** that compares candidate skills with job requirements and computes a match percentage.

Built with **Python, Django, SQLite (MySQL-ready), HTML, CSS, JavaScript** and a modern animated glassmorphism UI.

---

## ✨ Features

### Recruiter Module
- Post, edit, and delete jobs (title, company, location, type, salary, required skills, experience)
- Recruiter dashboard with stats (jobs posted, total/pending/accepted applications)
- View applicants for each job **automatically ranked by AI match score**
- Accept / reject / mark reviewing applications

### Candidate Module
- Upload resumes (file + skills + experience + education)
- Browse and search jobs (by title, company, location, or skill)
- See a live **AI match score ring** + matched & missing skills on every job detail page
- Apply to jobs with a cover letter
- Track applications and their status

### AI Skill Matching
- `portal/matcher.py` normalizes skills (handles aliases like `js`→`javascript`)
- Computes `matched / required` percentage
- Stores the score and matched-skills list on each application
- Recruiters see applicants sorted by match score

### UI / UX
- Animated gradient background with floating orbs
- Glassmorphism cards, gradient buttons, hover lifts
- Animated count-up stats, score rings, and match progress bars
- Typed-text hero subtitle and scroll-reveal cards
- Fully responsive

---

## 🛠 Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Django 5.x |
| Database | SQLite (default) — MySQL-ready (see below) |
| Frontend | HTML5, CSS3 (custom), Vanilla JS |
| Auth | Django auth + custom `User` model with role field |

---

## 📦 Project Structure
```
jobportal/
├── manage.py
├── requirements.txt
├── db.sqlite3
├── jobportal/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── portal/                 # Main app
│   ├── models.py           # User, Job, Resume, Application
│   ├── views.py
│   ├── matcher.py          # AI skill matching engine
│   ├── admin.py
│   ├── urls.py
│   └── management/commands/seed_demo.py
├── templates/
│   ├── base.html
│   └── portal/             # all page templates
├── static/
│   ├── css/style.css       # animated UI
│   └── js/main.js          # animations
└── media/                  # uploaded resumes & profile pics
```

---

## 🚀 How to Run on Your Own Computer (in VS Code)

> Prerequisites: **Python 3.10+** installed. Download from https://www.python.org/downloads/
> (Check the box **"Add Python to PATH"** during install on Windows.)

### Step 1 — Get the project
Unzip `AI-Job-Portal.zip` to a folder, e.g. `Desktop/AI-Job-Portal`.

### Step 2 — Open in VS Code
1. Open **VS Code**.
2. `File` → `Open Folder…` → select the unzipped `jobportal` folder (the one containing `manage.py`).
3. Open a terminal inside VS Code: `Terminal` → `New Terminal` (or press `` Ctrl+` ``).

### Step 3 — (Recommended) Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```
You should now see `(venv)` at the start of your terminal prompt.

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Apply database migrations
```bash
python manage.py migrate
```
This creates the SQLite database (`db.sqlite3`) with all tables.

### Step 6 — (Optional) Load demo data
This creates a sample recruiter, candidate, 3 jobs, a resume, and an application so you can try the app immediately:
```bash
python manage.py seed_demo
```
Demo logins:
- **Recruiter:** `recruiter1` / `demo1234`
- **Candidate:** `candidate1` / `demo1234`

### Step 7 — Create an admin user (optional)
```bash
python manage.py createsuperuser
```
Then visit `http://127.0.0.1:8000/admin/` to manage data via Django admin.

### Step 8 — Run the server
```bash
python manage.py runserver
```

### Step 9 — Open in browser
Go to **http://127.0.0.1:8000/**

You'll see the animated landing page. Click **Get Started** to register your own recruiter or candidate account, or log in with the demo accounts above.

---

## 🔄 Switching the Database to MySQL (optional)

The project uses SQLite by default so it runs with zero setup. To use MySQL:

1. Install the MySQL driver:
   ```bash
   pip install mysqlclient
   ```
2. Create a database in MySQL, e.g.:
   ```sql
   CREATE DATABASE jobportal_db CHARACTER SET utf8mb4;
   ```
3. Open `jobportal/settings.py`, comment out the SQLite block and uncomment the MySQL block, filling in your credentials:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'jobportal_db',
           'USER': 'root',
           'PASSWORD': 'yourpassword',
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   ```
4. Re-run migrations:
   ```bash
   python manage.py migrate
   ```

---

## 🧪 Try the AI Matching Flow

1. Log in as the **candidate** (`candidate1 / demo1234`).
2. Go to **Jobs** → open any job → you'll see an animated **AI Match Score ring** with matched and missing skills.
3. Click **Apply Now** → the score is saved to your application.
4. Log out, log in as the **recruiter** (`recruiter1 / demo1234`).
5. Open **Dashboard** → click **View Applicants** on a job → candidates are **ranked by match score**, with progress bars. Accept/reject from there.

---

## 🔧 Common Issues

| Problem | Fix |
|---------|-----|
| `python` not found (Windows) | Use `py` instead, or reinstall Python with "Add to PATH" checked |
| Port 8000 already in use | Run `python manage.py runserver 8080` |
| `pip` not found | Run `python -m pip install -r requirements.txt` |
| Changes not showing | Hard refresh the browser (Ctrl+F5) |
| Static files missing in production | Run `python manage.py collectstatic` |

---

## 📄 License
Free to use for learning and personal projects. Built as a portfolio/interview project.
