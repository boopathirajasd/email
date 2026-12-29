from django.contrib import admin  # Django admin site
from django.urls import path, include  # URL helpers
from django.conf import settings  # Project settings
from django.conf.urls.static import static  # Serve media files in development
from django.views.generic import TemplateView  # Simple static page

urlpatterns = [  # List of URL routes
    path('', TemplateView.as_view(template_name='home.html'), name='home_page'),  # Public home page
    path('admin/', admin.site.urls),  # Django admin
    path('accounts/', include('accounts.urls')),  # Login, registration, dashboards
    path('exams/', include('exams.urls')),  # Secure exam pages and proctor panel
]  # End urlpatterns

if settings.DEBUG:  # Only in development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # Serve uploaded media files
