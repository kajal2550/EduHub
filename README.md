# 🎓 EduHub - Modern E-Learning & Skill Development Platform

<div align="center">

![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3_Glassmorphism-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Tests](https://img.shields.io/badge/Unit_Tests-9%20Passed-success?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

**EduHub** is an interactive, full-stack web-based Learning Management System (LMS) and Developer Hub built with Python & Django. It combines course management, 2-Factor Email OTP authentication, student academic profiles, instructor grading dashboards, and real-time REST API technical feeds.

[Features](#-key-features) • [Architecture](#-curriculum--architecture-mapping-int253) • [Project Structure](#-project-directory-structure) • [Installation](#-quick-installation--setup-guide) • [Email OTP Setup](#-email-otp-configuration) • [Testing](#-running-automated-tests)

</div>

---

## ✨ Key Features

### 🔐 1. Advanced Authentication & Security
- **Multi-Role User Onboarding**: Dynamic registration for **Students** and **Instructors** with automated Django Group assignment.
- **Two-Factor Authentication (2FA) via Email OTP**: Secure 6-digit one-time password generated and dispatched to the user's email upon signup and login.
- **Self-Service Password Reset**: Email OTP-verified password recovery system.
- **Session Management**: Session tracking, active login state management, and secure logout.

### 📚 2. Course Management & Learning Hub
- **Course Catalogue & Dynamic Filtering**: Instant search by keyword, category slug, and difficulty level (*Beginner*, *Intermediate*, *Advanced*).
- **Interactive Lesson Player**: Sequential lesson navigation with enrollment access control.
- **Recently Viewed Tracker**: Session-based history displaying the last 4 courses visited across the platform.
- **Course Authoring**: Instructors can publish new courses and append modular lessons.

### 📝 3. Student Assessment & Instructor Dashboard
- **Assignment Submissions**: Students submit assignments with text solutions or file attachments.
- **Instructor Grading Portal**: Instructors evaluate student submissions with numerical scores and qualitative feedback.
- **Academic Profile**: Comprehensive student record tracking 10th/12th marks, graduation degree, department, parent details, and avatar image.

### 🌐 4. Real-Time REST API Integrations (Live Developer Stream)
- **Dev.to REST API**: Real-time technical articles stream categorized by tags (`python`, `django`, `webdev`, `javascript`, `database`).
- **GitHub Search API**: Real-time trending open-source educational repositories with stars, forks, and language badges.
- **Resilient Fallback Handling**: Graceful error catching preventing downtime if external APIs are unreachable.

### 🎨 5. Modern Glassmorphism UI & Interactive Assistant
- **Curated Theme System**: Sleek Dark Mode (default) & clean Light Mode with cookie persistence (`eduhub_theme`).
- **Modern Typography & Icons**: Google Fonts (*Outfit* + *Inter*) paired with FontAwesome 6 icons.
- **Embedded AI Chatbot**: Interactive floating assistant widget ready to guide students through courses, syllabus, and platform features.

---

## 🏛️ Curriculum & Architecture Mapping (INT253)

| Unit | Subject Focus | EduHub Implementation |
| :--- | :--- | :--- |
| **Unit I** | Django Setup & MTV Pattern | Project architecture, `eduhub_project`, `accounts`, `courses`, `core` modular apps. |
| **Unit II** | Views, URL Mapping & Parameters | Slugs (`<slug:slug>`), query parameters (`?q=`, `?category=`), custom `404`, `500`, `403` error handlers. |
| **Unit III** | Django Template Language (DTL) | Template inheritance (`base.html`), custom filters (`level_badge`, `format_minutes`, `grade_badge`), context processors. |
| **Unit IV** | Forms, CSRF & Validation | `UserRegistrationForm`, `UserProfileForm`, `CourseForm`, `AssignmentSubmissionForm`, CSRF protection, PRG pattern. |
| **Unit V** | Models, SQLite ORM & Admin | Relational schema (`OneToOneField`, `ForeignKey`), `select_related`, `annotate`, customized Django Admin headers. |
| **Unit VI** | Auth, Sessions & Middleware | 2FA Email OTP, `@login_required`, role authorization, session tracking, theme cookie toggling. |

---

## 📂 Project Directory Structure

```text
EduHub/
├── manage.py                          # Django CLI management script
├── requirements.txt                   # Project Python dependencies
├── .gitignore                         # Git exclusion rules
├── README.md                          # Comprehensive project documentation
├── db.sqlite3                         # SQLite database with sample seed data
│
├── eduhub_project/                    # Project Configuration Package
│   ├── __init__.py
│   ├── asgi.py                        # ASGI application interface
│   ├── wsgi.py                        # WSGI application interface
│   ├── settings.py                    # Settings, Database, Auth, SMTP config
│   └── urls.py                        # Master URL routing & custom error handlers
│
├── accounts/                          # User Management & 2FA App
│   ├── migrations/                    # Database migration history
│   ├── __init__.py
│   ├── admin.py                       # UserProfile & EmailOTP admin registration
│   ├── apps.py                        # Accounts app config & signal hooks
│   ├── forms.py                       # Registration, Profile, Login, OTP & Reset forms
│   ├── models.py                      # UserProfile, EmailOTP model definitions
│   ├── signals.py                     # Auto-create UserProfile on User registration
│   ├── tests.py                       # Automated unit tests for Auth & OTP lifecycle
│   ├── urls.py                        # Auth routes (/accounts/login, /register, etc.)
│   └── views.py                       # Auth controllers, OTP verification & profile logic
│
├── courses/                           # Courses, Lessons & Grading App
│   ├── migrations/
│   ├── templatetags/                  # Custom DTL template filters
│   │   ├── __init__.py
│   │   └── course_tags.py             # level_badge, format_minutes, grade_badge
│   ├── __init__.py
│   ├── admin.py                       # Course, Category, Lesson, Assignment admin
│   ├── apps.py
│   ├── forms.py                       # CourseForm, LessonForm, AssignmentSubmissionForm
│   ├── models.py                      # Category, Course, Lesson, Enrollment, Assignment, Submission
│   ├── tests.py                       # Unit tests for catalogue, detail, enrollment & sessions
│   ├── urls.py                        # Course catalogue, slug routing, instructor dashboard
│   └── views.py                       # Course views, enrollment handler & grading dashboard
│
├── core/                              # Main Pages & REST API Integrations App
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py                       # ContactMessage admin
│   ├── apps.py
│   ├── models.py                      # ContactMessage model
│   ├── services.py                    # Dev.to & GitHub REST API consumers
│   ├── tests.py                       # Core view and API integration tests
│   ├── urls.py                        # Home, About, Contact, Tech Feed, Theme toggle
│   └── views.py                       # Homepage, Live feed, Context processor, Error views
│
├── media/                             # User uploads directory
│   ├── avatars/                       # User profile avatars
│   └── assignments/                   # Student assignment uploads
│
├── static/                            # Static asset repository
│   ├── css/
│   │   └── style.css                  # Glassmorphism design system & animations
│   ├── js/
│   │   └── main.js                    # Interactive DOM scripts & chatbot widget
│   └── videos/                        # Course demo media
│
└── templates/                         # Django Template Engine Layouts
    ├── base.html                      # Master glassmorphic layout + AI chatbot
    ├── 403.html                       # Forbidden 403 error page
    ├── 404.html                       # Page Not Found 404 error page
    ├── 500.html                       # Server Error 500 page
    ├── accounts/
    │   ├── login.html                 # Login page
    │   ├── register.html              # Registration / Sign Up page
    │   ├── verify_otp.html            # 2FA 6-digit OTP verification screen
    │   ├── forgot_password.html       # Password reset request screen
    │   ├── reset_password.html        # New password entry screen
    │   └── profile.html               # Student / Instructor comprehensive dashboard
    ├── core/
    │   ├── home.html                  # Landing page with stats & featured courses
    │   ├── live_feed.html             # Real-time Dev.to & GitHub API feed
    │   ├── about.html                 # About platform & curriculum guide
    │   ├── contact.html               # Contact & support inquiry form
    │   └── syllabus.html              # Syllabus reference redirect
    └── courses/
        ├── course_list.html           # Searchable course catalogue
        ├── course_detail.html         # Course overview, syllabus & enrollment
        ├── course_form.html           # Instructor course creation form
        ├── lesson_detail.html         # Interactive lesson viewer
        ├── lesson_form.html           # Lesson authoring form
        ├── assignment_detail.html     # Assignment submission view
        └── instructor_dashboard.html  # Instructor grading portal
```

---

## ⚡ Quick Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com/kajal2550/EduHub.git
cd EduHub
```

### 2. Create and Activate a Virtual Environment
- **Windows (PowerShell / Command Prompt)**:
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations
```bash
python manage.py migrate
```

### 5. Create a Superuser / Administrator (Optional)
```bash
python manage.py createsuperuser
```

### 6. Run the Development Server
```bash
python manage.py runserver
```
Visit **`http://127.0.0.1:8000/`** (or **`http://127.0.0.1:8080/`**) in your web browser.

---

## 📧 Email OTP Configuration

EduHub features 2-Factor Authentication via email. To configure real Gmail delivery:

1. Open `eduhub_project/settings.py`.
2. Locate the email settings section:
   ```python
   EMAIL_HOST_USER = 'your_email@gmail.com'
   EMAIL_HOST_PASSWORD = 'your_16_digit_app_password'
   ```
3. Generate a 16-character **App Password** from your [Google Account Security Settings](https://myaccount.google.com/apppasswords) and paste it into `EMAIL_HOST_PASSWORD`.
4. If no credentials are provided, Django automatically falls back to `console.EmailBackend`, printing the OTP directly in your terminal.

---

## 🧪 Running Automated Tests

EduHub includes a comprehensive unit test suite covering registration, OTP verification, login, course querying, session tracking, and REST API services:

```bash
python manage.py test
```

### Expected Output:
```text
Creating test database for alias 'default'...
.........
----------------------------------------------------------------------
Ran 9 tests in 6.349s

OK
Destroying test database for alias 'default'...
```

---

## 👥 Default Demo Accounts

| Role | Username | Email | Access Permissions |
| :--- | :--- | :--- | :--- |
| **Superuser / Admin** | `admin` | `admin@eduhub.edu` | Full Django Administration & Instructor privileges |
| **Instructor** | `instructor_alex` | `alex@eduhub.edu` | Course creation, lesson editing, grading dashboard |
| **Student** | `student_john` | `john@student.edu` | Course enrollment, lesson access, assignment submissions |

---

## 📄 License
This project is licensed under the **MIT License**. Feel free to use, modify, and distribute for educational purposes.
