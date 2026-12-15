\# Online Medical Clinic Reservation System



A Django REST Framework project for managing online medical appointments, doctor schedules, booking capacity, and automated email notifications.



\## Features



\- JWT-based authentication and authorization

\- Separate user and admin roles

\- Doctor management and scheduling

\- Online appointment booking and cancellation

\- Appointment status management:

&#x20; - Pending

&#x20; - Confirmed

&#x20; - Cancelled

&#x20; - Completed

\- Prevention of duplicate bookings and race conditions

\- Appointment capacity management

\- Available time-slot API

\- Automated email notifications

\- Daily appointment reminder command

\- PostgreSQL database support

\- Persian (Jalali) date display

\- API documentation with Swagger and ReDoc

\- Automated tests



\## Tech Stack



\- Python

\- Django

\- Django REST Framework

\- PostgreSQL

\- Simple JWT

\- drf-spectacular



\## Project Structure



```text

clinic\_reservation/

├── accounts/

├── appointments/

├── config/

├── doctors/

├── notifications/

├── static/

├── templates/

├── .env.example

├── .gitignore

├── manage.py

├── requirements.txt

└── schema.yml

```



\## Installation



\### 1. Clone the repository



```bash

git clone <REPOSITORY\_URL>

cd clinic\_reservation

```



\### 2. Create and activate a virtual environment



Windows:



```powershell

python -m venv .venv

.venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file or configure the following environment variables in your operating system:



```env

DJANGO\_SECRET\_KEY=your-secret-key

DB\_PASSWORD=your-database-password

GMAIL\_APP\_PASSWORD=your-gmail-app-password

```



Never commit real credentials or secret keys to GitHub.



\### 5. Configure PostgreSQL



Create a PostgreSQL database named:



```text

clinic\_reservation

```



Configure the database connection in `config/settings.py` using your environment variables.



\### 6. Apply migrations



```bash

python manage.py migrate

```



\### 7. Create an admin user



```bash

python manage.py createsuperuser

```



\### 8. Run the development server



```bash

python manage.py runserver

```



The application will be available at:



```text

http://127.0.0.1:8000/

```



\## API Documentation



After starting the server:



\- Swagger UI: `/api/docs/`

\- ReDoc: `/api/redoc/`

\- OpenAPI Schema: `/api/schema/`



\## Main API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| POST | `/api/accounts/register/` | Register a user |

| POST | `/api/accounts/login/` | Obtain JWT tokens |

| POST | `/api/accounts/token/refresh/` | Refresh access token |

| GET | `/api/accounts/profile/` | User profile |

| GET | `/api/doctors/` | List active doctors |

| GET | `/api/doctors/{id}/schedules/` | Doctor schedules |

| POST | `/api/appointments/` | Create appointment |

| GET | `/api/appointments/my/` | User appointments |

| POST | `/api/appointments/{id}/cancel/` | Cancel appointment |

| GET | `/api/appointments/available-slots/` | Available time slots |

| GET | `/api/appointments/all/` | Admin appointment list |

| PATCH | `/api/appointments/{id}/status/` | Update appointment status |



\## Automated Tests



Run the test suite:



```bash

python manage.py test

```



The project currently includes 31 automated tests covering models, APIs, permissions, appointment ownership, and race-condition handling.



\## Email Reminders



The project includes a Django management command for sending appointment reminders:



```bash

python manage.py send\_appointment\_reminders

```



On Windows, `run\_reminders.bat` can be scheduled using Windows Task Scheduler.



\## Security Notes



\- Keep `DEBUG=False` in production.

\- Use a strong, private Django secret key.

\- Never commit `.env` files, database backups, or personal data.

\- Configure `ALLOWED\_HOSTS` for your deployment environment.

\- Use HTTPS in production.



\## License



This project is available for educational and portfolio purposes. A formal license can be added before public distribution.

