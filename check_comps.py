
import os
import django
import sys

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao, Equipe, Partida

print("--- Verificando ID 4 ---")
comp = Competicao.objects.get(id=4)
print(f"Nome: '{comp.nome}' | Equipes: {comp.equipes_participantes.count()}")
partidas = Partida.objects.filter(competicao=comp)
print(f"Partidas criadas: {partidas.count()}")
