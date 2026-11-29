"""
Root-level WSGI entrypoint for Render and production servers.
Allows WSGI servers to load application from repository root seamlessly.
"""
import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent / 'backend'
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sdr_copilot.settings')

from sdr_copilot.wsgi import application
