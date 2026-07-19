from django.urls import path
from . import views

app_name = 'resources'

urlpatterns = [
    path('', views.inventory_list, name='inventory'),
    path('update/<int:pk>/', views.update_stock, name='update_stock'),
    path('dispatch/', views.dispatch_resource, name='dispatch'),
    path('history/', views.dispatch_history, name='history'),
]
