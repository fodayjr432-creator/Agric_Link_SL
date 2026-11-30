"""Django settings for the AgriLink SL backend.

Configuration is driven by environment variables (loaded from `.env` when
present). Database credentials and secret keys are never hardcoded.
"""
from pathlib import Path
import os
import secrets

from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env if present (local development). Never committed.
load_dotenv(BASE_DIR / ".env", override=False)

# ---------------------------------------------------------------------------
# Security / environment
# ---------------------------------------------------------------------------
def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


DEBUG = env_bool("DEBUG", default=False)
_DEVELOPMENT_SECRET_PLACEHOLDER = "dev-insecure-secret-key-do-not-use-in-production"
SECRET_KEY = os.getenv("SECRET_KEY", "").strip()
if not SECRET_KEY or SECRET_KEY == _DEVELOPMENT_SECRET_PLACEHOLDER:
    if DEBUG:
        # Development only. A stable key should be set in .env for local JWTs.
        SECRET_KEY = secrets.token_urlsafe(50)
    else:
        raise ImproperlyConfigured(
            "SECRET_KEY must be set to a strong random value when DEBUG=False"
        )

_default_hosts = "localhost,127.0.0.1" if DEBUG else ""
ALLOWED_HOSTS = [
    host.strip() for host in os.getenv("ALLOWED_HOSTS", _default_hosts).split(",") if host.strip()
]
if not DEBUG and not ALLOWED_HOSTS:
    raise ImproperlyConfigured("ALLOWED_HOSTS must be configured when DEBUG=False")

# ---------------------------------------------------------------------------
# Application definition
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    # AgriLink SL modules
    "accounts",
    "farmers",
    "buyers",
    "transporters",
    "products",
    "marketplace",
    "orders",
    "payments",
    "deliveries",
    "market_prices",
    "notifications",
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

ROOT_URLCONF = "agrilink.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

WSGI_APPLICATION = "agrilink.wsgi.application"
ASGI_APPLICATION = "agrilink.asgi.application"

# ---------------------------------------------------------------------------
# Database: PostgreSQL only (never SQLite)
# ---------------------------------------------------------------------------
_required_database_settings = (
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "DB_HOST",
    "DB_PORT",
)
_missing_database_settings = [name for name in _required_database_settings if not os.getenv(name)]
if _missing_database_settings:
    raise ImproperlyConfigured(
        "Missing PostgreSQL environment settings: " + ", ".join(_missing_database_settings)
    )

_database_name = os.environ["DB_NAME"]
_database_sslmode = os.getenv("DB_SSLMODE", "require").strip().lower()
if _database_sslmode not in {"require", "verify-ca", "verify-full"}:
    raise ImproperlyConfigured(
        "DB_SSLMODE must require an encrypted PostgreSQL connection "
        "(require, verify-ca, or verify-full)"
    )
try:
    _database_connect_timeout = int(os.getenv("DB_CONNECT_TIMEOUT", "10"))
except ValueError:
    raise ImproperlyConfigured("DB_CONNECT_TIMEOUT must be an integer number of seconds")
try:
    _database_conn_max_age = int(os.getenv("DB_CONN_MAX_AGE", "300"))
except ValueError:
    raise ImproperlyConfigured("DB_CONN_MAX_AGE must be an integer number of seconds")

_test_database_name = os.getenv("TEST_DB_NAME", f"test_{_database_name}")
if _database_name == _test_database_name:
    raise ImproperlyConfigured("TEST_DB_NAME must be different from DB_NAME")

# Application tables live in the ``agrilink`` schema. Django resolves
# unqualified table names via search_path (agrilink first, then public), so
# ``db_table='users'`` resolves to ``agrilink.users`` and framework tables
# (django_migrations, etc.) land in ``agrilink`` without colliding with any
# existing object (design doc R5). Override with DB_SEARCH_PATH if needed.
_db_search_path = os.getenv("DB_SEARCH_PATH", "agrilink,public").strip()

# Supabase Session Pooler (Supavisor) holds one server-side connection per
# client session. Django persistent connections therefore occupy a pooler
# slot for their lifetime. CONN_MAX_AGE is deliberately finite (never
# unlimited) and CONN_HEALTH_CHECKS detects connections the pooler has closed.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _database_name,
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
        "HOST": os.environ["DB_HOST"],
        "PORT": os.environ["DB_PORT"],
        "CONN_MAX_AGE": _database_conn_max_age,
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {
            "sslmode": _database_sslmode,
            "connect_timeout": _database_connect_timeout,
            "options": f"-c search_path={_db_search_path}",
        },
        "TEST": {
            "NAME": _test_database_name,
        },
    }
}

# ---------------------------------------------------------------------------
# Custom user model
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Custom authentication against agrilink.users (password_hash, role_id).
AUTHENTICATION_BACKENDS = [
    "accounts.backends.AgrilinkDatabaseBackend",
]

# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True)
    SECURE_HSTS_PRELOAD = env_bool("SECURE_HSTS_PRELOAD", default=True)

# ---------------------------------------------------------------------------
# Django REST Framework
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_RENDERER_CLASSES": (
        "rest_framework.renderers.JSONRenderer",
    ),
}

# ---------------------------------------------------------------------------
# JWT (simplejwt)
# ---------------------------------------------------------------------------
from datetime import timedelta  # noqa: E402

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", "60"))
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_LIFETIME_DAYS", "7"))
    ),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
    "SIGNING_KEY": SECRET_KEY,
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
}
