from django.urls import path
from . import views

urlpatterns = [
    path('take-subscription/', views.take_subscription,
         name='technician_take_subscription'),
    
]
