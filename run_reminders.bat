@echo off
chcp 65001 > nul
cd /d D:\clinic_reservation
call .venv\Scripts\activate.bat
if not exist logs mkdir logs
python -X utf8 manage.py send_reminders >> logs\reminders.log 2>&1
