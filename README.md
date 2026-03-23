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

4. Run the server:

   ```bash
   python manage.py runserver
   ```

5. Open in browser:

   ```
   http://127.0.0.1:8000/
   ```

## Role-Based Flow

- Register as NGO or Donor.
- Login redirects automatically:
  - NGO -> NGO Dashboard
  - Donor -> Donor Dashboard
    
## Here are some snap shots
<img width="1868" height="876" alt="Screenshot 2026-03-23 144538" src="https://github.com/user-attachments/assets/82800414-ba38-4c41-b379-8af8b4cac48d" />
<img width="1858" height="874" alt="Screenshot 2026-03-23 144848" src="https://github.com/user-attachments/assets/1d205e77-3906-4760-9af7-2768f26879b8" />
<img width="1859" height="859" alt="Screenshot 2026-03-23 144918" src="https://github.com/user-attachments/assets/f5041e67-6708-4a9f-a44b-745c8d36c0d8" />
<img width="1865" height="858" alt="Screenshot 2026-03-23 144932" src="https://github.com/user-attachments/assets/9f685e06-f378-4e82-a73d-9a9fe1e7a7b4" />
<img width="1857" height="860" alt="Screenshot 2026-03-23 144947" src="https://github.com/user-attachments/assets/12ae1761-352b-42be-a4c3-6ea4e645d663" />





