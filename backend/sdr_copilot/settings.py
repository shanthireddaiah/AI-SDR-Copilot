"""
Django settings for sdr_copilot project.
AI SDR Research Copilot - Enterprise & Fresher Portfolio Edition
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent if (BASE_DIR.parent / 'frontend').exists() else BASE_DIR

# Load environment variables from .env file (supports root or backend location)
if (ROOT_DIR / '.env').exists():
    load_dotenv(ROOT_DIR / '.env')
elif (BASE_DIR / '.env').exists():
    load_dotenv(BASE_DIR / '.env')
else:
    load_dotenv()

# ChromaDB vector store directory (persisted in project root)
CHROMA_STORE_DIR = ROOT_DIR / 'chromadb_store'

# --- Environment Variable Validation ---
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-ai-sdr-copilot-default-key')
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 't')

ALLOWED_HOSTS_RAW = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver,*')
ALLOWED_HOSTS = ['*'] if DEBUG else [host.strip() for host in ALLOWED_HOSTS_RAW.split(',')]

# Support Render automatic hostname assignment
RENDER_EXTERNAL_HOSTNAME = os.getenv('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

AUTHENTICATION_BACKENDS = [
    'accounts.backends.EmailOrUsernameModelBackend',
]

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'demo')

if not SECRET_KEY or SECRET_KEY == 'django-insecure-ai-sdr-copilot-default-key':
    sys.stderr.write("WARNING: Using default Django SECRET_KEY. Set SECRET_KEY in .env for production deployment.\n")

if OPENAI_API_KEY.strip().lower() in ('demo', 'your_openai_api_key_here', ''):
    sys.stdout.write("[INFO] AI SDR Copilot running in zero-dependency Demo Mode (built-in mock intelligence).\n")


# Application definition

INSTALLED_APPS = [
    # Django default core apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party Enterprise APIs & CORS
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',

    # AI SDR Custom Apps (7 Modular Apps)
    'accounts.apps.AccountsConfig',
    'dashboard.apps.DashboardConfig',
    'research.apps.ResearchConfig',
    'rag.apps.RagConfig',
    'chat.apps.ChatConfig',
    'outreach.apps.OutreachConfig',
    'settings.apps.SettingsConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'sdr_copilot.urls'

FRONTEND_BUILD_DIR = ROOT_DIR / 'frontend' / 'build'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            FRONTEND_BUILD_DIR,
            BASE_DIR / 'templates',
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

WSGI_APPLICATION = 'sdr_copilot.wsgi.application'


# Database Configuration - Cloud PostgreSQL (Render) / Local MySQL / SQLite
import dj_database_url

_database_url = os.getenv('DATABASE_URL')

if _database_url:
    # Production / Cloud: Automatically parse DATABASE_URL (standard on Render, Neon, Supabase)
    _ssl_req = os.getenv('DB_SSL_REQUIRE', 'True').lower() in ('true', '1', 't')
    _conn_max_age = int(os.getenv('DB_CONN_MAX_AGE', '600'))
    DATABASES = {
        'default': dj_database_url.config(
            default=_database_url,
            conn_max_age=_conn_max_age,
            conn_health_checks=True,
            ssl_require=_ssl_req,
        )
    }
else:
    # Individual environment variables or local development
    _is_render = bool(os.getenv('RENDER') or os.getenv('RENDER_EXTERNAL_HOSTNAME'))
    _db_engine = os.getenv('DB_ENGINE')
    if not _db_engine or (_is_render and _db_engine == 'django.db.backends.mysql' and os.getenv('DB_HOST', '127.0.0.1') in ('127.0.0.1', 'localhost')):
        # On Render without explicit remote DB, fall back to SQLite to prevent 127.0.0.1 connection errors
        if _is_render:
            _db_engine = 'django.db.backends.sqlite3'
        else:
            _db_engine = 'django.db.backends.mysql'

    _db_default_port = '5432' if 'postgresql' in _db_engine else ('3307' if 'mysql' in _db_engine else '')
    _db_default_name = str(BASE_DIR / 'db.sqlite3') if 'sqlite' in _db_engine else 'ai_sdr_db'

    _db_config = {
        'ENGINE': _db_engine,
        'NAME': os.getenv('DB_NAME') or _db_default_name,
        'USER': os.getenv('DB_USER', 'root' if 'mysql' in _db_engine else ''),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', '127.0.0.1' if 'mysql' in _db_engine else ''),
        'PORT': os.getenv('DB_PORT') or _db_default_port,
    }

    if 'mysql' in _db_engine:
        _db_config['OPTIONS'] = {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        }
    elif 'postgresql' in _db_engine:
        _ssl_required = os.getenv('DB_SSL_REQUIRE', 'True').lower() in ('true', '1', 't')
        if _ssl_required:
            _db_config.setdefault('OPTIONS', {})['sslmode'] = 'require'

    DATABASES = {'default': _db_config}


# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# CORS Configuration for React Frontend
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
if (FRONTEND_BUILD_DIR / 'static').exists():
    STATICFILES_DIRS.append(FRONTEND_BUILD_DIR / 'static')

STATIC_ROOT = BASE_DIR / 'staticfiles'

# Media files (Uploaded PDF documents in project root)
MEDIA_URL = '/media/'
MEDIA_ROOT = ROOT_DIR / 'media'

# Authentication URLs
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'dashboard:index'
LOGOUT_REDIRECT_URL = 'accounts:login'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- Python Logging Configuration ---
LOGS_DIR = BASE_DIR / 'logs'
os.makedirs(LOGS_DIR, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} [{name}:{lineno}] {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': LOGS_DIR / 'sdr_copilot.log',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'accounts': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'research': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'outreach': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'rag': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'chat': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
