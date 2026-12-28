# Rastreador de Clases (Django)

## Usar
Doble clic en `iniciar.bat`. Hace una copia en `respaldos/` y abre http://127.0.0.1:8000

## Base de datos
La misma de Supabase que usa la app anterior (tablas `class_sessions` y `observations`).
Django no crea ni modifica tablas. El plan gratis pausa el proyecto si pasa una semana sin uso.

## Dónde está cada cosa
- `clases/supabase.py`: lectura y escritura en la base
- `clases/servicios.py`: meses, contadores, historial y validación
- `clases/views.py`: lo que ocurre en cada acción
- `clases/templates/` y `clases/static/`: pantalla

## Probar
`.venv\Scripts\python manage.py test` (usa datos simulados)

## Publicar en Render (para usarla en el celular)
Web Service conectado a este repositorio:
- Root Directory: `django`
- Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start Command: `gunicorn config.wsgi`
- Variables: `APP_PASSWORD` (tu contraseña) y `DJANGO_SECRET_KEY` (texto largo al azar)

En el plan gratis la app se duerme si no se usa y tarda un poco en despertar.
