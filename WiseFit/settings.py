import os
from pathlib import Path
import sys

from dotenv import load_dotenv

# Load environment variables from .env file.
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Deployment mode: strip() also handles accidental spaces in PWS Environs.
PRODUCTION = os.getenv("PRODUCTION", "False").strip().lower() == "true"

# Require a real secret key in production. The fallback is only for local development.
SECRET_KEY = os.getenv("SECRET_KEY", "").strip()
if not SECRET_KEY:
    if PRODUCTION:
        raise RuntimeError("SECRET_KEY belum diatur di environment variables")
    SECRET_KEY = "django-insecure-local-development-only-change-me"

# Never expose Django's detailed error page in production.
DEBUG = False if PRODUCTION else (
    os.getenv("DEBUG", "True").strip().lower() == "true"
)

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "zidan-fauzan-wearwise.pws.cs.ui.ac.id"]
if DEBUG:
    ALLOWED_HOSTS.append("10.0.2.2")  # Android emulator -> local Django server.
CSRF_TRUSTED_ORIGINS = ["https://zidan-fauzan-wearwise.pws.cs.ui.ac.id"]
CORS_ALLOWED_ORIGINS = [
    value.strip() for value in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if value.strip()
]
CORS_ALLOWED_ORIGIN_REGEXES = [r"^http://(localhost|127\.0\.0\.1)(:[0-9]+)?$"] if DEBUG else []
CORS_URLS_REGEX = r"^/api/.*$"

# Application definition

# Application definition.
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "main",
    "wardrobe",  # Modul 1
    "worth_to_buy_analyzer.apps.WorthToBuyAnalyzerConfig",  # Modul 2
    "carbon_footprint",  # Modul 3
    "lifecycle",  # Modul 4
    "dashboard",  # Modul 5
    "seed_data",
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "WiseFit.urls"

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

WSGI_APPLICATION = "WiseFit.wsgi.application"

# Database configuration.
if PRODUCTION:
    # Normalize text fields to avoid accidental leading/trailing spaces
    # in PWS Environs (especially DB_HOST and PRODUCTION).
    db_name = os.getenv("DB_NAME", "").strip()
    db_user = os.getenv("DB_USER", "").strip()
    db_password = os.getenv("DB_PASSWORD", "")  # Preserve password exactly.
    db_host = os.getenv("DB_HOST", "").strip()
    db_port = os.getenv("DB_PORT", "5432").strip() or "5432"
    db_schema = os.getenv("SCHEMA", "public").strip() or "public"

    missing_vars = [
        name
        for name, value in {
            "DB_NAME": db_name,
            "DB_USER": db_user,
            "DB_PASSWORD": db_password,
            "DB_HOST": db_host,
        }.items()
        if not value
    ]

    if missing_vars:
        raise RuntimeError(
            "Environment variables database belum lengkap: "
            + ", ".join(missing_vars)
        )

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": db_name,
            "USER": db_user,
            "PASSWORD": db_password,
            "HOST": db_host,
            "PORT": db_port,
            "OPTIONS": {
                "options": f"-c search_path={db_schema}",
                "connect_timeout": 10,
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

LOGIN_URL = "main:login"
LOGIN_REDIRECT_URL = "main:show_main"
LOGOUT_REDIRECT_URL = "main:login"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.TokenAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PAGINATION_CLASS": "WiseFit.api.StandardPagination",
    "EXCEPTION_HANDLER": "WiseFit.api.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "60/min", "user": "300/min", "auth": "10/min"},
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

if "test" in sys.argv:
    REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"].update({"anon": "100000/min", "user": "100000/min"})

SPECTACULAR_SETTINGS = {
    "TITLE": "WearWise API",
    "DESCRIPTION": (
        "API untuk aplikasi Flutter WearWise.\n\n"
        "Autentikasi: kirim header `Authorization: Token <token>` (token dari /api/auth/login/).\n\n"
        "Format error seragam di semua endpoint:\n"
        '`{"success": false, "code": "validation_error", "message": "...", "errors": {...}}`\n\n'
        "Daftar dipaginasi: `count, page, page_size, total_pages, next, previous, results`."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PERMISSIONS": ["rest_framework.permissions.AllowAny"],
    "SERVE_AUTHENTICATION": [],
    "COMPONENT_SPLIT_REQUEST": True,
    "ENUM_NAME_OVERRIDES": {
        "CarbonCategoryEnum": "carbon_footprint.constants.CATEGORY_CHOICES",
    },
}

# Password validation.
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization.
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files.
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
WHITENOISE_USE_FINDERS = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CLIMATIQ_API_KEY = os.environ.get("CLIMATIQ_API_KEY", "")
CLIMATIQ_DATA_VERSION = "^38"
