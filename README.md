# NGO Connect

NGO Connect is a role-based donation platform built with Django and SQLite where users register as either NGOs or Donors and get role-specific dashboards.

## Features

- Registration with role selection (NGO or Donor)
- Secure login/logout with hashed passwords
- Role-based dashboard redirection after login
- NGO features:
  - Create donation requests
  - View posted requests
  - See donor offers
  - Accept/reject/complete donation offers
  - Chat with donors after acceptance
- Donor features:
  - Browse NGO requests
  - Search and filter requests
  - Submit donation offers
  - Track donation status
  - Chat with NGOs after acceptance

## Tech Stack

- Backend: Django (Python)
- Database: SQLite
- Frontend: HTML, CSS, JavaScript

## Project Structure

ngo_connect/
- manage.py
- db.sqlite3
- requirements.txt
- README.md
- app/
  - admin.py
  - models.py
  - views.py
  - urls.py
  - migrations/
- ngo_connect/
  - settings.py
  - urls.py
- templates/
  - base.html
  - home.html
  - register.html
  - login.html
  - ngo_dashboard.html
  - donor_dashboard.html
  - create_request.html
  - browse_requests.html
  - chat.html
- static/
  - style.css
  - main.js

## Setup Instructions

1. Open terminal in the project root.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Apply migrations:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. (Optional) Create an admin account:

   ```bash
   python manage.py createsuperuser
   ```

5. Run the server:

   ```bash
   python manage.py runserver
   ```

6. Open in browser:

   ```
   http://127.0.0.1:8000/
   ```

## Role-Based Flow

- Register as NGO or Donor.
- Login redirects automatically:
  - NGO -> NGO Dashboard
  - Donor -> Donor Dashboard

## Notes

- Password hashing is handled by Django authentication.
- Chat is unlocked only when a donation offer is accepted.
- SQLite is used by default and configured in settings.
