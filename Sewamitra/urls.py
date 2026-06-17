
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from admin_panel.admin import custom_admin_site


def home(request):
    return render(request, 'auth_app/index.html') 

urlpatterns = [
    path('', home, name='home'),
  
    path('auth/', include('auth_app.urls')),
    path('jobs/', include('jobs.urls')),
    path('admin/', include('admin_panel.urls')),
    path('payment/', include('payment.urls')),
    path('chat/', include('chat.urls')),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)




