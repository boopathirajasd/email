import os  # Environment variables
from django.core.asgi import get_asgi_application  # ASGI app factory

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  # Settings module
application = get_asgi_application()  # ASGI application object
