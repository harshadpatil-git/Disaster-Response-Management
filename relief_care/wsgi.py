"""WSGI config for Relief-Care project."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'relief_care.settings')
application = get_wsgi_application()
