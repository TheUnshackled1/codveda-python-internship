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

---

## Task 2: Basic File Encryption/Decryption (GUI & CLI)

Encrypts and decrypts files using symmetric **Fernet** encryption (`cryptography` library). Real `.key` files (`secret.key`) are excluded by `.gitignore`—click **Generate Key** (or Option 1 in CLI) before encrypting or decrypting.

```bash
python Level_3_Advanced/task2_file_encryption/encryptor.py
```

Or run the 4-option interactive CLI menu:
```bash
python Level_3_Advanced/task2_file_encryption/encryptor.py --cli
```

#### 🖥️ Desktop Application Output Preview

| 01. Key Ready & Sample Loaded | 02. Encrypted Output (`.enc`) | 03. Decrypted Restored Text | 04. `InvalidToken` Error Handling |
| :---: | :---: | :---: | :---: |
| ![Key Ready](screenshots/05_encryptor_key_ready.png) | ![Encrypted File](screenshots/06_encryptor_encrypted.png) | ![Decrypted File](screenshots/07_encryptor_decrypted.png) | ![InvalidToken Error](screenshots/08_encryptor_error.png) |

---

## Task 3: N-Queens Problem (GUI & CLI)

Solves the classic $N$-Queens problem on a 2D chessboard using recursive backtracking with $O(1)$ column and diagonal constraint tracking sets. See [task3_n_queens/README.md](task3_n_queens/README.md) for algorithm & complexity notes.

```bash
python Level_3_Advanced/task3_n_queens/n_queens.py
```

Or run in command-line mode:
```bash
python Level_3_Advanced/task3_n_queens/n_queens.py --cli --n 4
```

#### 🖥️ Desktop Application Output Preview

| 01. $4 \times 4$ Solution (`1 of 2`) | 02. $8 \times 8$ Solution (`1 of 92`) | 03. No Solution (`N = 2`) | 04. Invalid Input Handling |
| :---: | :---: | :---: | :---: |
| ![4-Queens](screenshots/09_nqueens_4.png) | ![8-Queens](screenshots/10_nqueens_8.png) | ![No Solution](screenshots/11_nqueens_no_solution.png) | ![Invalid Input](screenshots/12_nqueens_error.png) |
