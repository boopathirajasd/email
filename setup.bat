@echo off
cd /d "%~dp0"
echo First time setup (local computer only)
if not exist venv python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt || goto :error
python manage.py migrate || goto :error
python manage.py create_demo_data || goto :error
python manage.py add_language_tests || goto :error
python manage.py add_100_mark_test --assign-all || goto :error
echo.
echo SETUP FINISHED. Now double-click run.bat
pause
exit /b
:error
echo SETUP FAILED - take a screenshot of this window
pause
