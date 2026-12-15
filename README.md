# Beauty Salon Appointment System
**Student:** Registration No. 2648063  
**Topic:** Beauty Salon Appointment System

A Django + SQLite full-stack application for managing salon services, staff members and customer appointments.

## Features
- Customer registration, login and logout (Django authentication)
- Admin and customer roles (Django staff/superuser vs normal user)
- Dashboard with appointment and service summaries
- Browse and search salon services
- Book appointments with date, time and optional notes
- Customers can view, edit and cancel their own appointments
- Staff/admin can view all appointments, add/edit/delete services and update appointment status
- Validation prevents booking appointments in the past and duplicate bookings for the same staff member/time
- Responsive HTML/CSS interface and Django template inheritance
- SQLite database

## Setup
Use Python 3.10+.

```bash
# 1. Extract the ZIP and open a terminal in this folder
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create database tables
python manage.py makemigrations accounts salon
python manage.py migrate
python manage.py loaddata salon/fixtures.json

# 4. Create admin account
python manage.py createsuperuser

# 5. Run the website
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Demo flow
1. Register a normal customer account.
2. Log in and browse services.
3. Book an appointment.
4. Log in as a staff/superuser account to manage services and all appointments.
5. Admin site: http://127.0.0.1:8000/admin/

## Roles and permissions
- **Customer:** browse services, book appointments, view/update/cancel only their own appointments.
- **Admin/staff:** manage services and see/update/delete all appointments.
Create a superuser using `createsuperuser`; Django automatically grants staff access to the management pages.

## Project structure
- `accounts/`: registration and authentication pages
- `salon/`: service and appointment models, forms, views and URLs
- `salon_project/`: project settings and root URL configuration
- `templates/`: shared layout and page templates
- `static/css/`: responsive styling

## Important notes
- The project uses SQLite (`db.sqlite3`) and creates it after migrations.
- Do not commit real passwords or secret keys to a public repository.
- Before submission, run the application and capture screenshots of the dashboard, service list, booking form and admin appointment list.
- Deployment is not included because hosting requires an account and environment-specific configuration.