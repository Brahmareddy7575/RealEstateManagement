from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.property_add_view, name='property_add'),
    path('<int:pk>/', views.property_detail_view, name='property_detail'),
    path('<int:pk>/edit/', views.property_edit_view, name='property_edit'),
    path('<int:pk>/delete/', views.property_delete_view, name='property_delete'),
]
