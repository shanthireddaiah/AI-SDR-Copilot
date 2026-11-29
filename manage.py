#!/usr/bin/env python
"""
Root-level Django management script wrapper.
Ensures seamless deployment whether running from repository root (Render default)
or from within the backend directory.
"""
import os
import sys
from pathlib import Path

# Add backend directory to sys.path so sdr_copilot and all apps can be imported
BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / 'backend' if (BASE_DIR / 'backend').exists() else BASE_DIR

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sdr_copilot.settings')

def main():
    """Run administrative tasks."""
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
