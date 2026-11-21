"""
URL configuration for real_estate_management project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from properties import views as property_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('properties/', include('properties.urls')),
    
    # Root alias routes for sheet-specific CRUD
    path('<str:sheet>/add/', property_views.sheet_property_add_view, name='root_sheet_property_add'),
    path('<str:sheet>/<int:pk>/change/', property_views.sheet_property_change_view, name='root_sheet_property_change'),
    path('<str:sheet>/<int:pk>/delete/', property_views.sheet_property_delete_view, name='root_sheet_property_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
