from django.urls import path
from . import views

urlpatterns = [
    # Generic property routes (preserved for detail, edit, restore)
    path('add/', views.property_add_view, name='property_add'),
    path('<int:pk>/', views.property_detail_view, name='property_detail'),
    path('<int:pk>/edit/', views.property_edit_view, name='property_edit'),
    path('<int:pk>/delete/', views.property_delete_view, name='property_delete'),
    path('<int:pk>/restore/', views.property_restore_view, name='property_restore'),

    # Sheet-specific CRUD routes (7 Sheets)
    path('<str:sheet>/add/', views.sheet_property_add_view, name='sheet_property_add'),
    path('<str:sheet>/<int:pk>/change/', views.sheet_property_change_view, name='sheet_property_change'),
    path('<str:sheet>/<int:pk>/delete/', views.sheet_property_delete_view, name='sheet_property_delete'),
]
