from django.urls import path
from . import views


app_name = 'students'

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('mark-attendance/', views.mark_attendance, name='mark_attendance'),
    path('update-profile/', views.update_profile, name='update_profile'),
]

