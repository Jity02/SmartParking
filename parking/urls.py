from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    # ===============================
    # HOME
    # ===============================
    path('', views.home, name="home"),

    # ===============================
    # AUTHENTICATION
    # ===============================
    path('register/', views.register, name="register"),
    path('login/', views.user_login, name="login"),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),


    # ===============================
    # OTP PASSWORD RESET SYSTEM
    # ===============================
    path('password-reset/', views.password_reset_request, name='password_reset'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('set-new-password/', views.set_new_password, name='set_new_password'),

    # ===============================
    # DASHBOARD
    # ===============================
    path('dashboard/', views.dashboard, name="dashboard"),
    path('dashboard/api/', views.dashboard_api, name="dashboard_api"),

    # ===============================
    # DELETE ACCOUNT
    # ===============================
    path('delete-account/', views.delete_account, name="delete_account"),
    path('resend-otp/', views.resend_otp, name='resend_otp'),
    path('support/', views.support, name='support'),

        path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html'
    ), name='password_reset'),


]
