#!/usr/bin/env python
"""
Root-level wrapper to invoke backend/init_admin.py seamlessly on Render or root environments.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / 'backend' if (BASE_DIR / 'backend').exists() else BASE_DIR

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sdr_copilot.settings')

if __name__ == '__main__':
    from init_admin import ensure_admin_exists
    import django
    django.setup()
    ensure_admin_exists()
