"""
eduhub_project URL Configuration

INT253: Web Development in Python using Django
Unit II: Views and URLs, URL mapping, parameters, error handling.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Custom error handlers (Unit II)
handler404 = 'core.views.custom_404_view'
handler500 = 'core.views.custom_500_view'
handler403 = 'core.views.custom_403_view'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('courses/', include('courses.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize Admin Site Headers (Unit V)
admin.site.site_header = "EduHub Administration Portal"
admin.site.site_title = "EduHub Admin"
admin.site.index_title = "Welcome to EduHub Management System (INT253)"
