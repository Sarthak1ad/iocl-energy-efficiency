"""Django settings for IOCL EII & Throughput Reporting Portal."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=False)
# Django UI does not display Excel-vs-Python comparison tables; skip 30MB .xlsm parsing on web requests.
os.environ.setdefault("IOCL_SKIP_EXCEL_SNAPSHOT", "1")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-iocl-local-dev-key-change-in-prod")
DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() in ("1", "true", "yes")
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "*"]
_extra_origins = [o.strip() for o in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]
CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://0.0.0.0:8000",
    *_extra_origins,
]
CSRF_COOKIE_NAME = "iocl_csrftoken"
SESSION_COOKIE_NAME = "iocl_sessionid"
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 28800  # 8 hours sliding window for active reporting sessions
SESSION_SAVE_EVERY_REQUEST = True
CSRF_USE_SESSIONS = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "django_portal.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "django_portal.wsgi.application"

from database.mysql_config import get_mysql_config

_MYSQL_CFG = get_mysql_config()

# Use MySQL iocl_energy_portal for Django portal tables alongside existing IOCL master/PHD tables
DATABASES = {
    "default": {
        "ENGINE": "mysql.connector.django",
        "NAME": _MYSQL_CFG["database"],
        "USER": _MYSQL_CFG["user"],
        "PASSWORD": _MYSQL_CFG["password"],
        "HOST": _MYSQL_CFG["host"],
        "PORT": str(_MYSQL_CFG["port"]),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {
            "charset": "utf8mb4",
            "use_pure": True,
<<<<<<< HEAD
            "ssl_disabled": _MYSQL_CFG["ssl_disabled"],
=======
            "connection_timeout": 10,
>>>>>>> upstream/main
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
