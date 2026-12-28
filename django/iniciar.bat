@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || goto :error
  .venv\Scripts\python -m pip install -r requirements.txt || goto :error
)
echo Guardando copia de seguridad...
.venv\Scripts\python manage.py respaldar || echo AVISO: no se pudo hacer la copia. Revisa que Supabase este activo.
start "" http://127.0.0.1:8000
.venv\Scripts\python manage.py runserver 127.0.0.1:8000
:error
pause
