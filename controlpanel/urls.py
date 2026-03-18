from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.admin_users, name='admin_users'),
    path('users/add/', views.admin_add_user, name='admin_add_user'),
    path('users/<int:user_id>/edit/', views.admin_edit_user, name='admin_edit_user'),
    path('users/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),
    path('reports/', views.admin_reports, name='admin_reports'),
    path('settings/', views.admin_settings, name='admin_settings'),

    path('toggle-status/<int:slot_id>/', views.toggle_status),
    path('toggle-lock/<int:slot_id>/', views.toggle_lock),
    path('toggle-maintenance/<int:slot_id>/', views.toggle_maintenance),
    path('toggle-override/<int:slot_id>/', views.toggle_override),
]