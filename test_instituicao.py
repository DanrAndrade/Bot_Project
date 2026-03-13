import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Instituicao, PerfilUsuario, Equipe

def verify_rf001_rf002():
    print("--- Verificando RF-001 e RF-002 ---")
    
    # Limpar dados de teste anteriores
    Equipe.objects.filter(nome="Equipe Teste Beta").delete()
    Instituicao.objects.filter(nome="Instituto Teste").delete()
    User.objects.filter(username="test_rep").delete()
    
    # 1. Criar Instituição (RF-001)
    inst = Instituicao.objects.create(
        nome="Instituto Teste",
        tipo="universidade"
    )
    print(f"Instituição Criada: {inst}")
    
    # 2. Criar Usuário e Perfil (RF-002)
    user = User.objects.create_user(username="test_rep", password="123")
    perfil = PerfilUsuario.objects.create(
        user=user,
        tipo_usuario="representante",
        instituicao=inst
    )
    print(f"Perfil Criado: {perfil} vinculado a {perfil.instituicao}")
    
    # 3. Criar Equipe vinculada (RF-007 parcial / Estrutura)
    equipe = Equipe.objects.create(
        nome="Equipe Teste Beta",
        instituicao=inst
    )
    print(f"Equipe Criada: {equipe} - {equipe.instituicao}")
    
    # Validações
    assert inst.nome == "Instituto Teste"
    assert perfil.tipo_usuario == "representante"
    assert perfil.instituicao == inst
    assert equipe.instituicao == inst
    
    print("--- SUCESSO: Estruturas de Instituição e Perfil funcionais! ---")

if __name__ == "__main__":
    try:
        verify_rf001_rf002()
    except Exception as e:
        print(f"--- ERRO: {e} ---")
