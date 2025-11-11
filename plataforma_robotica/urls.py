# Arquivo: plataforma_robotica/plataforma_robotica/urls.py

from django.contrib import admin
from django.urls import path, include  # Apenas estas importações são necessárias aqui

# REMOVA qualquer linha como 'from . import views' ou 'from .models import ...'

urlpatterns = [
    # URL do admin padrão do Django
    path('django-admin/', admin.site.urls), 
    
    # Linha que direciona todas as outras URLs para o app 'core'
    path('', include('core.urls', namespace='core')), 
]