@echo off
cd /d "%~dp0"
call venv\Scripts\activate
echo Open http://127.0.0.1:8000/  -  keep this window open
python manage.py runserver
pause
