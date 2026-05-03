from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/request-otp', views.request_otp),
    path('auth/register', views.register_user),
    path('auth/login-otp', views.login_with_otp),
    path('auth/login', views.login_user),
    path('auth/me', views.get_user),
    
    # Repos
    path('repos', views.repos_list),
    path('repos/verify', views.verify_repo),
    path('repos/<int:pk>', views.repo_detail),
    
    # Dashboard
    path('dashboard', views.get_dashboard_data),
    path('dashboard/sync', views.sync_data),
    
    # GitHub Auth
    path('auth/github', views.github_login),
    path('auth/github/callback', views.github_callback),
    
    # Online Editor / Compiler
    path('compile', views.execute_code),
    path('compile/status', views.get_compile_status),
    path('repos/push', views.push_to_github),
    path('repos/file', views.get_github_file),
]
