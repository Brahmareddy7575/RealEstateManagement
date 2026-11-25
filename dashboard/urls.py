from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('subcategory/<str:subcategory>/', views.subcategory_view, name='subcategory_dashboard'),
]
