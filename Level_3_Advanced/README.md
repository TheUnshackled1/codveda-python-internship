# Level 3 (Advanced)

This folder contains the Level 3 Python Development Internship tasks.

## Setup & Dependencies

Install the required packages:
```bash
pip install -r Level_3_Advanced/requirements.txt
```

## Task 1: Django Role-Based Task Manager (Auth & RBAC)

### 1. Configure Environment (Optional)
Copy `.env.example` to `.env` inside `Level_3_Advanced/task1_django_auth_app/` if you want custom settings (by default, local development uses SQLite and `ConsoleEmailBackend`):
```bash
cd Level_3_Advanced/task1_django_auth_app
copy .env.example .env
```

### 2. Run Migrations & Create an Admin Superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 3. Start the Development Server
```bash
python manage.py runserver
```
Open `http://127.0.0.1:8000/` in your browser:
- **Regular Users** sign up via `/accounts/register/` and can create, view, edit, toggle, and delete only their own tasks.
- **Admins** (superusers/staff or `role="admin"`) can manage all users' tasks and access `/admin-dashboard/` as well as `/admin/`.
- **Password Reset Demo:** Click **Forgot password?** on `/accounts/login/` and submit your email—Django prints the one-time reset link directly in your terminal (`django.core.mail.backends.console.EmailBackend`).

### 4. Run Automated Tests
```bash
python manage.py test
```

#### 🖥️ Web Application Output Preview

| 01. Login & Auth Portal | 02. Regular User Task List | 03. Create / Edit Task Form | 04. Admin Dashboard & RBAC |
| :---: | :---: | :---: | :---: |
| ![Login Screen](screenshots/01_login.png) | ![User Tasks](screenshots/02_user_tasks.png) | ![Create Task](screenshots/03_task_form.png) | ![Admin Dashboard](screenshots/04_admin_dashboard.png) |
