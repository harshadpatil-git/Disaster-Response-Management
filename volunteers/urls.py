from django.urls import path
from . import views

app_name = 'volunteers'

urlpatterns = [
    path('', views.volunteer_dashboard, name='dashboard'),
    path('accept/<int:incident_id>/', views.accept_incident, name='accept'),
    path('update-location/', views.update_location, name='update_location'),
    path('toggle-availability/', views.toggle_availability, name='toggle_availability'),
    path('assign/<int:incident_id>/', views.assign_volunteer, name='assign'),
    path('list/', views.volunteer_list, name='list'),
    path('api/suggest/<int:incident_id>/', views.api_suggest_volunteers, name='api_suggest'),
]
