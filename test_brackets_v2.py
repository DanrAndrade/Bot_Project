
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao, Modalidade, Equipe, Partida
from core.services.brackets import gerar_chaves, gerar_mata_mata

def text_bracket_generation():
    print("--- Testando Geração de Chaves ---")
    
    # Setup
    Partida.objects.all().delete()
    Equipe.objects.filter(nome__startswith="Equipe Bracket").delete()
    Competicao.objects.filter(nome="Torneio Bracket Teste").delete()
    
    mod, _ = Modalidade.objects.get_or_create(nome="Sumô Bracket", defaults={'num_rodadas': 3})
    comp = Competicao.objects.create(
        nome="Torneio Bracket Teste", 
        data="2024-12-01", 
        modalidade=mod,
        tipo_chave='mata_mata'
    )
    
    equipes = []
    for i in range(1, 9): # 8 Times (Potência de 2 perfeita)
        e = Equipe.objects.create(nome=f"Equipe Bracket {i}")
        equipes.append(e)
        comp.equipes_participantes.add(e)
        
    print(f"Competição criada com {comp.equipes_participantes.count()} equipes.")
    
    # Gerar Chaves
    resultado = gerar_chaves(comp)
    print(f"Resultado: {resultado}")
    
    partidas = Partida.objects.filter(competicao=comp).order_by('rodada', 'numero_partida')
    print(f"Total de partidas geradas: {partidas.count()}")
    
    assert partidas.count() == 7 # 8 times -> 4 + 2 + 1 = 7 jogos
    
    r1 = partidas.filter(rodada=1)
    assert r1.count() == 4
    
    r2 = partidas.filter(rodada=2)
    assert r2.count() == 2
    
    r3 = partidas.filter(rodada=3)
    assert r3.count() == 1 # Final
    
    # Verificar links (proxima_partida)
    # Jogo 1 e 2 da R1 devem apontar para Jogo ? da R2
    # Na minha lógica: Jogo 1 e 2 -> Jogo 5 (primeiro da R2)
    
    p1 = r1[0]
    p2 = r1[1]
    
    print(f"P1 Prox: {p1.proxima_partida}")
    print(f"P2 Prox: {p2.proxima_partida}")
    
    assert p1.proxima_partida == p2.proxima_partida
    assert p1.proxima_partida.rodada == 2
    
    print("--- SUCESSO: Chaveamento Mata-Mata 8 times OK ---")

if __name__ == "__main__":
    try:
        text_bracket_generation()
    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        traceback.print_exc()
