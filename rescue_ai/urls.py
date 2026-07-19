from django.urls import path
from . import views

app_name = 'rescue_ai'

urlpatterns = [
    path('<int:incident_id>/', views.chatbot_view, name='chatbot'),
    path('api/<int:incident_id>/generate/', views.api_generate_plan, name='api_generate'),
]
