
import os
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import (
    Instituicao, PerfilUsuario, Equipe, Competicao, Modalidade, 
    Patrocinador, Desafio, Palpite, Partida, Inspecao
)
from core.services.bracket_generator import BracketGenerator

def run():
    print(">>> Iniciando Verificacao da Fase Final <<<")

    # 1. Setup Basico
    user, _ = User.objects.get_or_create(username='test_final_user', defaults={'password': '123'})
    perfil, _ = PerfilUsuario.objects.get_or_create(user=user, defaults={'tipo_usuario': 'organizador'})
    
    inst, _ = Instituicao.objects.get_or_create(nome='Inst Test Final')
    mod, _ = Modalidade.objects.get_or_create(nome='Sumo Final', defaults={'num_rodadas': 3})
    
    comp_nome = f"Comp Final {date.today()}"
    comp, _ = Competicao.objects.get_or_create(nome=comp_nome, defaults={'data': date.today(), 'modalidade': mod})
    
    # 2. Testar Novos Modelos (Patrocinador, Desafio)
    pat = Patrocinador.objects.create(nome='Patrocinador Teste', competicao=comp)
    print(f"[OK] Patrocinador criado: {pat}")
    
    desafio = Desafio.objects.create(
        instituicao_origem=inst, 
        instituicao_destino=inst, # Desafio consigo mesmo rs
        mensagem="Duelo teste"
    )
    print(f"[OK] Desafio criado: {desafio}")
    
    # 3. Testar Regra de Negocio RN-006 (Inspecao para Bracket)
    print("\n>>> Verificando RN-006: Inspecao Obrigatoria <<<")
    
    # Criar equipes
    eq1, _ = Equipe.objects.get_or_create(nome='Robo Alpha', instituicao=inst)
    eq2, _ = Equipe.objects.get_or_create(nome='Robo Beta', instituicao=inst)
    eq3, _ = Equipe.objects.get_or_create(nome='Robo Gamma', instituicao=inst) # Vai falhar inspecao
    
    comp.equipes_participantes.set([eq1, eq2, eq3])
    
    # Tentar gerar chave SEM inspecoes
    print("--- Tentativa 1: Sem inspecoes ---")
    ok, msg = BracketGenerator.gerar_mata_mata(comp)
    print(f"Resultado: {ok}, Msg: {msg}")
    
    # Verificar partidas (deve ser 0 ou erro)
    count = Partida.objects.filter(competicao=comp).count()
    if count == 0 or not ok:
        print("[OK] Bloqueou geracao sem inspecao.")
    else:
        print(f"[FALHA] Gerou {count} partidas indevidamente!")
        
    # Realizar inspecoes (Apenas 2 aprovadas)
    Inspecao.objects.update_or_create(competicao=comp, equipe=eq1, defaults={'status': 'aprovado'})
    Inspecao.objects.update_or_create(competicao=comp, equipe=eq2, defaults={'status': 'aprovado'})
    Inspecao.objects.update_or_create(competicao=comp, equipe=eq3, defaults={'status': 'reprovado'})
    
    # Tentar gerar chave COM inspecoes parciais
    print("\n--- Tentativa 2: Com 2 equipes aprovadas ---")
    ok, msg = BracketGenerator.gerar_mata_mata(comp)
    print(f"Resultado: {ok}, Msg: {msg}")
    
    partidas = Partida.objects.filter(competicao=comp)
    count = partidas.count()
    
    # Com 2 equipes, deve gerar 1 partida (Final)
    if count == 1:
        p = partidas.first()
        print(f"[OK] Gerou corretamente 1 partida para 2 equipes aprovadas.")
        print(f"    Partida: {p.equipe_a} vs {p.equipe_b}")
        if eq3 in [p.equipe_a, p.equipe_b]:
             print("[FALHA] Equipe reprovada entrou na chave!")
        else:
             print("[OK] Equipe reprovada (Gamma) NAO entrou.")
    else:
        print(f"[FALHA] Esperado 1 partida, gerou {count}.")

    # 4. Testar Palpite
    if count > 0:
        p_match = partidas.first()
        palpite = Palpite.objects.create(usuario=perfil, partida=p_match, vencedor_apostado=eq1)
        print(f"\n[OK] Palpite registrado: {palpite}")

if __name__ == '__main__':
    run()
