from django.urls import path
from . import views

urlpatterns = [
    # Navigation views (Requirement 9)
    path('', views.home_view, name='home'),
    path('contact/', views.contact_view, name='contact'),
    path('doctor/<int:pk>/', views.doctor_profile_view, name='doctor_profile'),
    
    # Auth views (Requirement 13)
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/update/', views.profile_update_view, name='profile_update'),
    path('password-reset-mock/', views.password_reset_mock_view, name='password_reset_mock'),
    
    # AJAX CRUD API endpoints (Requirement 12 & 14)
    path('api/doctors/', views.api_doctor_list, name='api_doctor_list'),
    path('api/doctors/create/', views.api_doctor_create, name='api_doctor_create'),
    path('api/doctors/<int:pk>/update/', views.api_doctor_update, name='api_doctor_update'),
    path('api/doctors/<int:pk>/delete/', views.api_doctor_delete, name='api_doctor_delete'),
    
    # Paytm Integration (Requirement 16)
    path('paytm/checkout/<int:appt_id>/', views.paytm_checkout, name='paytm_checkout'),
    path('paytm/callback/', views.paytm_callback, name='paytm_callback'),
    
    # OAuth Integration Info (Requirement 19)
    path('social-auth-info/', views.social_auth_info_view, name='social_auth_info'),
    
    # Google Maps Doctor Locations (Requirement 20)
    path('locations/', views.locations_view, name='locations'),
]
