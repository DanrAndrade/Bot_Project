import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from core.models import Competicao, Equipe, Partida, Penalidade
from datetime import date

def test_penalidades():
    print("--- Testando Sistema de Penalidades (RF-014) ---")
    
    # Limpar dados antigos
    Competicao.objects.filter(nome="Teste Penalidades").delete()
    Equipe.objects.filter(nome__startswith="Equipe Pen").delete()
    
    # Criar competição
    comp = Competicao.objects.create(nome="Teste Penalidades", data=date.today())
    
    # Criar equipes
    equipe_a = Equipe.objects.create(nome="Equipe Pen A")
    equipe_b = Equipe.objects.create(nome="Equipe Pen B")
    
    comp.equipes_participantes.set([equipe_a, equipe_b])
    print(f"✓ Competição criada: {comp.nome}")
    
    # Criar partida
    partida = Partida.objects.create(
        competicao=comp,
        equipe_a=equipe_a,
        equipe_b=equipe_b,
        rodada=1,
        numero_partida=1,
        status='andamento'
    )
    print(f"✓ Partida criada: {partida}")
    
    # Aplicar penalidade
    penalidade = Penalidade.objects.create(
        partida=partida,
        equipe=equipe_a,
        tipo='perda_pontos',
        valor_pontos=10,
        motivo='Violação de regra técnica'
    )
    print(f"✓ Penalidade aplicada: {penalidade}")
    
    # Verificar penalidade
    assert Penalidade.objects.filter(partida=partida).count() == 1
    assert penalidade.equipe == equipe_a
    assert penalidade.valor_pontos == 10
    
    print("✓ Teste de Penalidades PASSOU!")
    print()

def test_palpites():
    print("--- Testando Sistema de Palpites (RF-018/RF-019) ---")
    
    from core.models import Palpite, PerfilUsuario
    from django.contrib.auth.models import User
    
    # Criar usuário de teste
    user, created = User.objects.get_or_create(username='teste_palpite', defaults={'email': 'teste@test.com'})
    if created:
        user.set_password('senha123')
        user.save()
    
    # Criar perfil
    perfil, _ = PerfilUsuario.objects.get_or_create(user=user, defaults={'tipo_usuario': 'representante'})
    
    # Buscar partida agendada
    comp = Competicao.objects.create(nome="Teste Palpites", data=date.today())
    equipe_a = Equipe.objects.create(nome="Time Palpite A")
    equipe_b = Equipe.objects.create(nome="Time Palpite B")
    
    partida = Partida.objects.create(
        competicao=comp,
        equipe_a=equipe_a,
        equipe_b=equipe_b,
        rodada=1,
        numero_partida=1,
        status='agendada'
    )
    
    # Criar palpite
    palpite = Palpite.objects.create(
        usuario=perfil,
        partida=partida,
        vencedor_apostado=equipe_a
    )
    print(f"✓ Palpite criado: {palpite}")
    
    # Finalizar partida
    partida.vencedor = equipe_a
    partida.status = 'finalizada'
    partida.save()
    
    # Calcular acerto
    palpite.acertou = (palpite.vencedor_apostado == partida.vencedor)
    palpite.save()
    
    assert palpite.acertou == True
    print(f"✓ Palpite acertou: {palpite.acertou}")
    print("✓ Teste de Palpites PASSOU!")
    print()

def test_desafios():
    print("--- Testando Desafios entre Instituições (RF-004) ---")
    
    from core.models import Desafio, Instituicao
    
    # Criar instituições
    inst_a = Instituicao.objects.create(nome="IFBA Campus Salvador", tipo='escola')
    inst_b = Instituicao.objects.create(nome="IFBA Campus Vitória da Conquista", tipo='escola')
    
    # Criar desafio
    desafio = Desafio.objects.create(
        instituicao_origem=inst_a,
        instituicao_destino=inst_b,
        mensagem="Desafiamos vocês para uma competição amistosa!",
        status='pendente'
    )
    print(f"✓ Desafio criado: {desafio}")
    
    # Aceitar desafio
    desafio.status = 'aceito'
    desafio.save()
    
    assert desafio.status == 'aceito'
    print(f"✓ Desafio aceito: {desafio.status}")
    print("✓ Teste de Desafios PASSOU!")
    print()

def test_patrocinadores():
    print("--- Testando Patrocinadores (RF-021) ---")
    
    from core.models import Patrocinador
    
    # Criar patrocinador global
    patrocinador_global = Patrocinador.objects.create(
        nome="Empresa Tech Global",
        competicao=None  # Global
    )
    print(f"✓ Patrocinador global criado: {patrocinador_global.nome}")
    
    # Criar patrocinador específico
    comp = Competicao.objects.first()
    if comp:
        patrocinador_especifico = Patrocinador.objects.create(
            nome="Patrocinador Local",
            competicao=comp
        )
        print(f"✓ Patrocinador específico criado: {patrocinador_especifico.nome}")
    
    assert Patrocinador.objects.filter(competicao__isnull=True).count() >= 1
    print("✓ Teste de Patrocinadores PASSOU!")
    print()

if __name__ == "__main__":
    try:
        test_penalidades()
        test_palpites()
        test_desafios()
        test_patrocinadores()
        print("\n=== TODOS OS TESTES PASSARAM! ===")
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
