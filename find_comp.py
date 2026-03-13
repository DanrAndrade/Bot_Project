import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao

comp = Competicao.objects.first()
if comp:
    print(f"Competicao ID: {comp.id}")
else:
    print("Nenhuma competicao encontrada.")
