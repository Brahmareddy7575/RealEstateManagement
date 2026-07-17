from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('users/', views.manage_users_view, name='manage_users'),
    path('users/create/', views.user_create_view, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit_view, name='user_edit'),
    path('users/<int:pk>/delete/', views.user_delete_view, name='user_delete'),
    path('users/<int:pk>/toggle-login/', views.user_toggle_login_view, name='user_toggle_login'),
    path('users/<int:pk>/toggle-admin/', views.user_toggle_admin_view, name='user_toggle_admin'),
    path('users/<int:pk>/reset-password/', views.user_reset_password_view, name='user_reset_password'),
]
