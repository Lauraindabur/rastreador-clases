import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

# La misma base de datos que usa la app actual (clave "publishable", pensada para ser pública).
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://pvphoznljubmkgcnghhn.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "sb_publishable_rk1HIgUBoWkpTkn202lfeA_Yb7HOqGz")

# En el servidor (Render define la variable RENDER) la app exige contraseña y clave fija.
EN_SERVIDOR = "RENDER" in os.environ
DEBUG = os.environ.get("DJANGO_DEBUG", "0" if EN_SERVIDOR else "1") == "1"
CONTRASENA = os.environ.get("APP_PASSWORD", "")
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not DEBUG and not (CONTRASENA and SECRET_KEY):
    raise ImproperlyConfigured("Faltan las variables APP_PASSWORD y DJANGO_SECRET_KEY")
SECRET_KEY = SECRET_KEY or get_random_secret_key()

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
if os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
# Render recibe el HTTPS y reenvía la petición a la app.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_COOKIE_SECURE = not DEBUG

INSTALLED_APPS = ["django.contrib.messages", "django.contrib.staticfiles", "clases"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "clases.acceso.exigir_contrasena",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

# Sin base de datos propia de Django: no hay migraciones que puedan tocar tus tablas.
DATABASES = {}
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"

LANGUAGE_CODE = "es"
USE_TZ = True
TIME_ZONE = os.environ.get("ZONA_HORARIA", "America/Bogota")
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
if not DEBUG:
    STORAGES = {"staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"}}
