
from pathlib import Path
import os
import dj_database_url


# =====================================================
# BASE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# =====================================================
# ENVIRONMENT VARIABLES
# =====================================================

# Read KEY=value lines from the local .env file.
# Never upload the .env file to GitHub.

ENV_FILE = BASE_DIR / '.env'

if ENV_FILE.exists():
    for line in ENV_FILE.read_text(
        encoding='utf-8-sig'
    ).splitlines():

        if '=' in line and not line.lstrip().startswith('#'):
            key, value = line.split('=', 1)
            os.environ.setdefault(
                key.strip(),
                value.strip()
            )


# dev-only-change-me-in-production=====================================================
# SECRET KEY AND DEBUG
# =====================================================

SECRET_KEY = os.environ.get("SECRET_KEY", "**********")

DEBUG = os.environ.get("DEBUG", "False") == "True"

if not SECRET_KEY or SECRET_KEY == "********":
    raise RuntimeError(
        "Set a real SECRET_KEY environment variable when DEBUG is False."
    )


# =====================================================
# ALLOWED HOSTS
# =====================================================

ALLOWED_HOSTS = [
    '127.0.0.1',
    'localhost',
    'testserver',
    '.vercel.app',
] + [
    host.strip()
    for host in os.environ.get(
        'ALLOWED_HOSTS', ''
    ).split(',')
    if host.strip()
]


if not DEBUG and SECRET_KEY == '*************':
    raise RuntimeError(
        'Set a real SECRET_KEY environment variable '
        'when DEBUG is False.'
    )


# =====================================================
# CSRF CONFIGURATION
# =====================================================

CSRF_TRUSTED_ORIGINS = [
    'https://' + host.strip()
    for host in os.environ.get(
        'ALLOWED_HOSTS', ''
    ).split(',')
    if host.strip()
]

CSRF_TRUSTED_ORIGINS.append(
    'https://*.vercel.app'
)


# =====================================================
# INSTALLED APPLICATIONS
# =====================================================

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Custom applications
    'accounts',
    'training',
    'exams',
    'security',
]


# =====================================================
# MIDDLEWARE
# =====================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# =====================================================
# URL AND WSGI CONFIGURATION
# =====================================================

ROOT_URLCONF = 'config.urls'

WSGI_APPLICATION = 'config.wsgi.application'


# =====================================================
# TEMPLATE CONFIGURATION
# =====================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [
            BASE_DIR / 'templates'
        ],

        'APP_DIRS': True,

        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# =====================================================
# DATABASE CONFIGURATION
# =====================================================

# Read Neon PostgreSQL connection URL.
DATABASE_URL = os.environ.get('DATABASE_URL')

# 1. Production: Neon PostgreSQL
if DATABASE_URL:

    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=0,
            ssl_require=True
        )
    }

# 2. Local: MySQL
elif os.environ.get('DB_ENGINE', 'sqlite') == 'mysql':

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',

            'NAME': os.environ.get(
                'DB_NAME',
                'rajanivi_db'
            ),

            'USER': os.environ.get(
                'DB_USER',
                'root'
            ),

            'PASSWORD': os.environ.get(
                'DB_PASSWORD',
                ''
            ),

            'HOST': os.environ.get(
                'DB_HOST',
                '127.0.0.1'
            ),

            'PORT': os.environ.get(
                'DB_PORT',
                '3306'
            ),
        }
    }

# 3. Local: PostgreSQL
elif os.environ.get('DB_ENGINE') == 'postgres':

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',

            'NAME': os.environ.get('DB_NAME'),

            'USER': os.environ.get('DB_USER'),

            'PASSWORD': os.environ.get('DB_PASSWORD'),

            'HOST': os.environ.get('DB_HOST'),

            'PORT': os.environ.get(
                'DB_PORT',
                '5432'
            ),

            'CONN_MAX_AGE': 0,
        }
    }

# 4. Local: SQLite
else:

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# =====================================================
# CUSTOM USER MODEL
# =====================================================

AUTH_USER_MODEL = 'accounts.User'


# =====================================================
# PASSWORD VALIDATION
# =====================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'UserAttributeSimilarityValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'MinimumLengthValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'CommonPasswordValidator'
        ),
    },

    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'NumericPasswordValidator'
        ),
    },
]


# =====================================================
# LANGUAGE AND TIMEZONE
# =====================================================

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


# =====================================================
# STATIC FILE CONFIGURATION
# =====================================================

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [
    BASE_DIR / 'static'
] if (BASE_DIR / 'static').exists() else []


# =====================================================
# MEDIA FILE CONFIGURATION
# =====================================================

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


# =====================================================
# DEFAULT PRIMARY KEY
# =====================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# =====================================================
# LOGIN AND LOGOUT
# =====================================================

LOGIN_URL = 'login'

LOGIN_REDIRECT_URL = 'dashboard'

LOGOUT_REDIRECT_URL = 'login'


# =====================================================
# SESSION SECURITY
# =====================================================

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

SESSION_COOKIE_AGE = 8 * 60 * 60


# =====================================================
# CSRF SECURITY
# =====================================================

CSRF_COOKIE_SAMESITE = 'Lax'


# =====================================================
# BROWSER SECURITY
# =====================================================

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = 'DENY'

SECURE_REFERRER_POLICY = 'same-origin'

SECURE_PROXY_SSL_HEADER = (
    'HTTP_X_FORWARDED_PROTO',
    'https'
)


# =====================================================
# PRODUCTION SECURITY
# =====================================================

if not DEBUG:

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    # Vercel already provides HTTPS.
    # Avoid redirect loops behind the proxy.
    SECURE_SSL_REDIRECT = False

    SECURE_HSTS_SECONDS = 31536000

    SECURE_HSTS_INCLUDE_SUBDOMAINS = True


# =====================================================
# EMAIL CONFIGURATION
# =====================================================

EMAIL_HOST_USER = os.environ.get(
    'EMAIL_HOST_USER',
    ''
)

EMAIL_HOST_PASSWORD = os.environ.get(
    'EMAIL_HOST_PASSWORD',
    ''
).replace(' ', '')

EMAIL_HOST = os.environ.get(
    'EMAIL_HOST',
    'smtp.gmail.com'
)

EMAIL_PORT = int(
    os.environ.get('EMAIL_PORT', '587')
)

EMAIL_USE_TLS = True

EMAIL_TIMEOUT = 15


# Use SMTP when credentials are available.
# Otherwise use the console backend.

EMAIL_BACKEND = (
    'django.core.mail.backends.smtp.EmailBackend'
    if EMAIL_HOST_USER and EMAIL_HOST_PASSWORD
    else 'django.core.mail.backends.console.EmailBackend'
)


DEFAULT_FROM_EMAIL = (
    EMAIL_HOST_USER or 'no-reply@rajanivi.local'
)


SITE_URL = os.environ.get(
    'SITE_URL',
    ''
).rstrip('/')

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')  # Trust Vercel HTTPS header

# ===== ONLINE SETUP BLOCK =====
from urllib.parse import urlsplit, unquote

if os.environ.get('DATABASE_URL'):  # Neon database (online)
    _db = urlsplit(os.environ['DATABASE_URL'])
    DATABASES = {'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': _db.path.lstrip('/'),
        'USER': unquote(_db.username or ''),
        'PASSWORD': unquote(_db.password or ''),
        'HOST': _db.hostname,
        'PORT': _db.port or 5432,
        'OPTIONS': {'sslmode': 'require'},
    }}

if os.environ.get('VERCEL'):  # Running on Vercel
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SITE_URL = SITE_URL or 'https://email-eta-nine.vercel.app'
