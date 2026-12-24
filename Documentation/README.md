# FAST CARS — Car Rental Booking System

**Team members:** Idowu Abdulrahman and Rubie

## Package contents
- `Source_Code/frontend/` — HTML, CSS, JavaScript, and image assets.
- `Source_Code/backend/` — Django project, apps, migrations, tests, and dependency list.
- `Documentation/FAST_CARS_Project_Report.pdf` — project report.
- `Documentation/PROJECT_DOCUMENTATION.md` — detailed technical notes and API/ER information.
- `Documentation/Screenshots/` — screenshots already present in the supplied project. Add final screenshots of all major working flows before submission.
- `Database_Backup/` — SQLite database backup and JSON data export.
- `Testing/Testing_Evidence.pdf` — test plan and evidence status checklist.

## Software needed
- Python 3.10+ (Python version supported by your installed Django release)
- Modern web browser
- Visual Studio Code or another editor
- VS Code Live Server or another static file server (optional but recommended)

## Run the backend (Windows PowerShell)
1. Open PowerShell in `Source_Code/backend`.
2. Create a virtual environment: `py -m venv .venv`
3. Activate it: ` .\.venv\Scripts\Activate.ps1`
4. Install dependencies: `pip install -r requirements.txt`
5. Apply migrations: `python manage.py migrate`
6. Load starter vehicle/site content if needed: `python manage.py seed_demo_data`
7. Create a local administrator if needed: `python manage.py createsuperuser`
8. Run automated tests: `python manage.py test`
9. Start the API: `python manage.py runserver 8001`
10. Open Django Admin at `http://127.0.0.1:8001/admin/`.

## Run the frontend
Open `Source_Code/frontend/` in VS Code and use Live Server. The original setup expects a local origin such as `http://127.0.0.1:5500`. Keep the frontend URL consistent with the backend's CORS/CSRF settings.

## Database restore
The provided SQLite backup is `Database_Backup/fastcars_db_backup.sqlite3`. To use it as the active local database, stop the backend and copy it into `Source_Code/backend/` as `db.sqlite3`. Back up any existing database before replacing it. Alternatively, run migrations and the seed command to create a fresh development database. The JSON export is included as an additional data backup.

## Demo login credentials
No password is printed in this README. If you need demo users, run `python manage.py seed_demo_data --demo-users`; the source documentation describes the optional demo account values. Change demo passwords before public deployment. If the supplied database has an existing admin user, use the password known to the project team; otherwise create a new superuser. Do not send real or private passwords in the public submission.

## Security notes
- `.env` and virtual-environment folders have intentionally been excluded from this submission package.
- Do not add secret keys, email app passwords, personal credentials, or real customer data to the ZIP.
- This is a local development project. Before deployment, configure a new secret key, `DEBUG=False`, allowed hosts, HTTPS, secure cookies, and production email/CORS/CSRF settings.

## Final checks before submitting
- Fill in the institution/course/batch/date fields in the report if required.
- Add screenshots of Cars, Car Details/booking, Register, Login, Dashboard, password change/reset, Contact, and Admin.
- Run `python manage.py test` on the exact submission copy and record the actual result in `Testing/Testing_Evidence.pdf`.
- Confirm whether your centre also requires separate eProject Status Reports and the Feedback Form.
- Rename the final ZIP to match your official batch/group naming rule.
