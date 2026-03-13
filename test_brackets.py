import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao, Equipe, Partida
from core.services.bracket_generator import BracketGenerator
from datetime import date

def verify_brackets():
    print("--- Verificando Rodada (Mata-mata) ---")
    
    # Limpar dados antigos
    Competicao.objects.filter(nome="Torneio Bracket Test").delete()
    Equipe.objects.filter(nome__startswith="Time Bracket").delete()
    
    # Criar competição
    comp = Competicao.objects.create(nome="Torneio Bracket Test", data=date.today())
    
    # Criar 8 equipes
    equipes = []
    for i in range(8):
        e = Equipe.objects.create(nome=f"Time Bracket {i+1}")
        equipes.append(e)
        
    comp.equipes_participantes.set(equipes)
    print(f"Competição criada com 8 equipes.")
    
    # Gerar Chave Mata-mata
    sucesso, msg = BracketGenerator.gerar_mata_mata(comp)
    print(f"Resultado Geração: {sucesso} - {msg}")
    
    assert sucesso is True
    
    # Verificar Partidas Criadas
    # 8 times -> 7 partidas (4 quartas, 2 semis, 1 final)
    partidas = Partida.objects.filter(competicao=comp).order_by('rodada', 'numero_partida')
    count = partidas.count()
    print(f"Partidas geradas: {count}")
    
    assert count == 7
    
    # Verificar Estrutura (Rodada 1 deve ter times, Rodada 2 deve estar vazia mas linkada)
    p_r1 = partidas.filter(rodada=1)
    p_r2 = partidas.filter(rodada=2)
    p_r3 = partidas.filter(rodada=3)
    
    print(f'Rodada 1 (Quartas): {p_r1.count()} jogos')
    print(f'Rodada 2 (Semis): {p_r2.count()} jogos')
    print(f'Rodada 3 (Final): {p_r3.count()} jogos')
    
    assert p_r1.count() == 4
    assert p_r2.count() == 2
    assert p_r3.count() == 1
    
    # Verificar Links
    jogo_1 = p_r1.first()
    print(f"Jogo 1: {jogo_1} -> Vai para: {jogo_1.proxima_partida}")
    assert jogo_1.proxima_partida is not None
    assert jogo_1.proxima_partida in p_r2
    
    # Testar Fluxo de Vencedor
    print("--- Simulando Vencedor Jogo 1 ---")
    jogo_1.status = 'finalizada'
    jogo_1.vencedor = jogo_1.equipe_a
    jogo_1.save()
    
    BracketGenerator.atualizar_fluxo_mata_mata(comp)
    
    # Recarregar próxima partida
    prox = Partida.objects.get(id=jogo_1.proxima_partida.id)
    print(f"Próxima Partida atualizada: {prox} - Equipe A: {prox.equipe_a}")
    
    assert prox.equipe_a == jogo_1.equipe_a
    
    print("--- SUCESSO: Lógica de Brackets validada! ---")

if __name__ == "__main__":
    try:
        verify_brackets()
    except Exception as e:
        print(f"--- ERRO: {e} ---")
        import traceback
        traceback.print_exc()
