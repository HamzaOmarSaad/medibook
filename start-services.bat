@echo off
setlocal

set "ROOT=%~dp0"

echo Starting MediBook services...
echo.

start "Appointment  :5001" cmd /k "cd /d "%ROOT%services\appointment" && .venv\Scripts\python.exe app.py"
start "Doctor       :5002" cmd /k "cd /d "%ROOT%services\doctor"      && .venv\Scripts\python.exe app.py"
start "Billing      :5003" cmd /k "cd /d "%ROOT%services\billing"     && .venv\Scripts\python.exe app.py"
start "Patient      :5004" cmd /k "cd /d "%ROOT%services\patient"     && .venv\Scripts\python.exe app.py"
start "Notification :5005" cmd /k "cd /d "%ROOT%services\notification" && .venv\Scripts\python.exe app.py"

echo 5 service windows opened.
echo.
echo   Appointment  http://localhost:5001/health
echo   Doctor       http://localhost:5002/health
echo   Billing      http://localhost:5003/health
echo   Patient      http://localhost:5004/health
echo   Notification http://localhost:5005/health
echo.
echo Close each window to stop that service.
