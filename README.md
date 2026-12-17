# Online Medical Clinic Reservation System

A backend application for managing online medical appointments, doctor schedules, booking capacity, and automated email reminders.

Built with **Python, Django, Django REST Framework, and PostgreSQL**.

## Features

- JWT authentication and token refresh
- Separate user and administrator roles
- User registration and profile management
- Doctor management and scheduling
- Online appointment booking and cancellation
- Appointment status management:
  - Pending
  - Confirmed
  - Cancelled
  - Completed
- Available appointment time-slot API
- Appointment capacity management
- Protection against duplicate bookings and concurrent booking conflicts
- Automated email reminders
- Persian language and timezone support
- Swagger and ReDoc API documentation
- Automated backend test suite

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django | Backend framework |
| Django REST Framework | REST API |
| PostgreSQL | Database |
| Simple JWT | Authentication |
| drf-spectacular | API documentation |

## Project Structure

```text
clinic-reservation/
├── accounts/
├── appointments/
│   └── management/
│       └── commands/
├── config/
├── doctors/
├── notifications/
├── static/
├── templates/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
├── run_reminders.bat
└── schema.yml
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/mmdghw/clinic-reservation.git
cd clinic-reservation
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

The application reads environment variables directly from the operating system.

For local development, configure them in PowerShell:

```powershell
$env:DJANGO_SECRET_KEY="your-secret-key"
$env:DB_PASSWORD="your-database-password"
$env:GMAIL_APP_PASSWORD="your-gmail-app-password"
$env:DEBUG="True"
```

Do not use real credentials in source code or commit them to GitHub.

### 5. Configure PostgreSQL

Create a PostgreSQL database named:

```text
clinic_reservation
```

The default database configuration uses:

- Database: `clinic_reservation`
- User: `postgres`
- Host: `localhost`
- Port: `5432`

You can override these values using environment variables.

### 6. Apply database migrations

```powershell
python manage.py migrate
```

### 7. Create an administrator account

```powershell
python manage.py createsuperuser
```

### 8. Run the development server

```powershell
python manage.py runserver
```

Application URL:

http://127.0.0.1:8000/

## API Documentation

After starting the server:

| Documentation | URL |
|---|---|
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |
| OpenAPI Schema | `/api/schema/` |

## Main API Endpoints

### Accounts

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/accounts/register/` | Register a new user |
| POST | `/api/accounts/login/` | User login |
| POST | `/api/accounts/token/refresh/` | Refresh JWT token |
| GET | `/api/accounts/profile/` | Retrieve user profile |

### Doctors

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/doctors/` | List active doctors |
| GET | `/api/doctors/{id}/schedules/` | Retrieve doctor schedules |

### Appointments

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/appointments/` | Create an appointment |
| GET | `/api/appointments/my/` | Retrieve user's appointments |
| POST | `/api/appointments/{id}/cancel/` | Cancel an appointment |
| GET | `/api/appointments/available-slots/` | Retrieve available time slots |
| GET | `/api/appointments/all/` | Administrator appointment list |
| PATCH | `/api/appointments/{id}/status/` | Update appointment status |

## Automated Tests

Run the test suite:

```powershell
python manage.py test
```

The latest recorded test run completed successfully with **42 passing tests**.

The tests cover:

- Models and serializers
- API functionality
- Authentication and permissions
- Appointment ownership
- Booking capacity
- Concurrent booking and race-condition handling

## Email Reminders

The project includes a management command for sending appointment reminders:

```powershell
python manage.py send_reminders
```

On Windows, `run_reminders.bat` can be used with Windows Task Scheduler to automate reminder execution.

Email configuration requires Gmail SMTP settings and an application password.

## Security

- Keep `DEBUG=False` in production.
- Use a strong and private Django secret key.
- Never commit `.env` files or real credentials.
- Keep database backups and personal data out of the repository.
- Configure `ALLOWED_HOSTS` for the deployment environment.
- Use HTTPS in production.

## Project Status

The backend implementation and automated tests are completed.

The frontend is planned as a separate development stage.

## Author

**Mohammad**

GitHub: https://github.com/mmdghw

Project: https://github.com/mmdghw/clinic-reservation

---

*This project was developed for educational and portfolio purposes. No formal open-source license has been specified.*