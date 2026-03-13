# Arquivo: plataforma_robotica/plataforma_robotica/urls.py

from django.contrib import admin
from django.urls import path, include  # Apenas estas importações são necessárias aqui

# REMOVA qualquer linha como 'from . import views' ou 'from .models import ...'

urlpatterns = [
    # URL do admin padrão do Django
    path('django-admin/', admin.site.urls), 
    
    # API Mobile para app Android
    path('api/mobile/', include('core.api_urls')),
    
    # Linha que direciona todas as outras URLs para o app 'core'
    path('', include('core.urls')),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)