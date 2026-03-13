import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao, Equipe, Partida, Inspecao, Penalidade
from datetime import date

def verify_inspection_penalty():
    print("--- Verificando Inspeção e Penalidades ---")
    
    # Setup
    comp, _ = Competicao.objects.get_or_create(nome="Insp Test", defaults={'data': date.today()})
    eq, _ = Equipe.objects.get_or_create(nome="RobotInspector")
    
    # 1. Criar Inspeção
    inspecao = Inspecao.objects.create(
        competicao=comp,
        equipe=eq,
        peso_medido=1.5,
        dimensoes_ok=True,
        status='aprovado'
    )
    print(f"Inspeção criada: {inspecao}")
    assert inspecao.status == 'aprovado'
    assert float(inspecao.peso_medido) == 1.5
    
    # 2. Criar Partida e Penalidade
    partida = Partida.objects.create(
        competicao=comp,
        equipe_a=eq,
        rodada=1,
        numero_partida=100
    )
    
    penalidade = Penalidade.objects.create(
        partida=partida,
        equipe=eq,
        tipo='advertencia',
        motivo='Demora no start'
    )
    print(f"Penalidade criada: {penalidade}")
    
    assert penalidade.partida == partida
    assert penalidade.equipe == eq
    
    print("--- SUCESSO: Backend de Inspeção/Penalidades operacional! ---")

if __name__ == "__main__":
    verify_inspection_penalty()
