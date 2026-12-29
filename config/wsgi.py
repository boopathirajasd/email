import os  # Environment variables
from django.core.wsgi import get_wsgi_application  # WSGI app factory

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  # Settings module
application = get_wsgi_application()  # WSGI application object
