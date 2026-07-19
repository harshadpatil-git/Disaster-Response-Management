from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list, name='list'),
    path('<int:pk>/read/', views.mark_as_read, name='mark_read'),
    path('mark-all-read/', views.mark_all_read, name='mark_all_read'),
    path('api/count/', views.api_unread_count, name='api_count'),
    path('api/recent/', views.api_recent_notifications, name='api_recent'),
]
