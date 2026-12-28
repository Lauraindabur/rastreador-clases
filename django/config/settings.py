import os
from pathlib import Path

from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

# La misma base de datos que usa la app actual (clave "publishable", pensada para ser pública).
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://pvphoznljubmkgcnghhn.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "sb_publishable_rk1HIgUBoWkpTkn202lfeA_Yb7HOqGz")

# shortcut: configurado solo para usarse en este equipo; antes de publicarlo en internet,
# poner DJANGO_DEBUG=0, añadir inicio de sesión y servir los estáticos aparte.
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS = ["django.contrib.messages", "django.contrib.staticfiles", "clases"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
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
