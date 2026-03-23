from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('ngo/dashboard/', views.ngo_dashboard, name='ngo_dashboard'),
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('requests/create/', views.create_request, name='create_request'),
    path('requests/browse/', views.browse_requests, name='browse_requests'),
    path('requests/<int:request_id>/donate/', views.donate_to_request, name='donate_to_request'),
    path('donations/<int:donation_id>/status/', views.update_donation_status, name='update_donation_status'),
    path('requests/<int:request_id>/complete/', views.mark_request_completed, name='mark_request_completed'),
    path('chat/<int:donation_id>/', views.chat_view, name='chat'),
]
