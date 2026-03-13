# Arquivo: populate_db.py
# Script para popular o banco de dados com dados hipotéticos

import os
import django
from datetime import date, timedelta

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'plataforma_robotica.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Modalidade, Criterio, Equipe, Integrante, Competicao, Pontuacao, VotoPublico

def limpar_dados():
    """Remove todos os dados existentes (exceto superusers)"""
    print("🗑️  Limpando dados antigos...")
    VotoPublico.objects.all().delete()
    Pontuacao.objects.all().delete()
    Competicao.objects.all().delete()
    Integrante.objects.all().delete()
    Equipe.objects.all().delete()
    Criterio.objects.all().delete()
    Modalidade.objects.all().delete()
    print("✅ Dados limpos!")

def criar_modalidades():
    """Cria modalidades de robótica"""
    print("\n🎯 Criando modalidades...")
    
    modalidades_data = [
        {
            'nome': 'Sumô de Robôs',
            'descricao': 'Competição onde robôs tentam empurrar o adversário para fora do ringue',
            'regras': 'O robô deve permanecer dentro do círculo. Ganha quem empurrar o adversário para fora 2 de 3 vezes.',
            'num_rodadas': 3,
            'criterios': ['Vitórias', 'Empurrões', 'Tempo no Ringue']
        },
        {
            'nome': 'Seguidor de Linha',
            'descricao': 'Robô autônomo que segue uma linha preta em um percurso',
            'regras': 'O robô deve completar o percurso no menor tempo possível sem sair da linha.',
            'num_rodadas': 2,
            'criterios': ['Tempo', 'Precisão', 'Velocidade Média']
        },
        {
            'nome': 'Labirinto',
            'descricao': 'Robô autônomo que encontra a saída de um labirinto',
            'regras': 'O robô deve encontrar a saída do labirinto no menor tempo possível.',
            'num_rodadas': 2,
            'criterios': ['Tempo', 'Eficiência', 'Autonomia']
        },
        {
            'nome': 'Cabo de Guerra',
            'descricao': 'Dois robôs conectados por uma corda tentam puxar o adversário',
            'regras': 'Ganha quem puxar o adversário por 1 metro primeiro.',
            'num_rodadas': 3,
            'criterios': ['Vitórias', 'Força de Tração', 'Resistência']
        },
        {
            'nome': 'Resgate',
            'descricao': 'Robô deve resgatar vítimas em um cenário de desastre',
            'regras': 'O robô deve encontrar e resgatar o maior número de vítimas no tempo limite.',
            'num_rodadas': 1,
            'criterios': ['Vítimas Resgatadas', 'Tempo', 'Precisão']
        }
    ]
    
    modalidades = []
    for mod_data in modalidades_data:
        criterios_nomes = mod_data.pop('criterios')
        modalidade = Modalidade.objects.create(**mod_data, status='active')
        
        # Criar critérios
        for criterio_nome in criterios_nomes:
            Criterio.objects.create(modalidade=modalidade, nome=criterio_nome)
        
        modalidades.append(modalidade)
        print(f"  ✅ {modalidade.nome} ({len(criterios_nomes)} critérios)")
    
    return modalidades

def criar_equipes(modalidades):
    """Cria equipes de robótica"""
    print("\n👥 Criando equipes...")
    
    equipes_data = [
        {
            'nome': 'RoboTitans',
            'lider': 'João Silva',
            'descricao': 'Equipe veterana com 5 anos de experiência',
            'integrantes': ['João Silva', 'Maria Santos', 'Pedro Oliveira', 'Ana Costa'],
            'modalidades': [0, 1]  # Sumô e Seguidor
        },
        {
            'nome': 'MechWarriors',
            'lider': 'Carlos Souza',
            'descricao': 'Especialistas em combate de robôs',
            'integrantes': ['Carlos Souza', 'Juliana Lima', 'Rafael Alves'],
            'modalidades': [0, 3]  # Sumô e Cabo de Guerra
        },
        {
            'nome': 'AutoBots',
            'lider': 'Fernanda Rocha',
            'descricao': 'Focados em robótica autônoma',
            'integrantes': ['Fernanda Rocha', 'Lucas Martins', 'Beatriz Ferreira', 'Gabriel Asafe'],
            'modalidades': [1, 2]  # Seguidor e Labirinto
        },
        {
            'nome': 'TechnoForce',
            'lider': 'Ricardo Mendes',
            'descricao': 'Equipe de engenharia mecatrônica',
            'integrantes': ['Ricardo Mendes', 'Camila Dias', 'Bruno Carvalho'],
            'modalidades': [0, 1, 3]  # Sumô, Seguidor e Cabo de Guerra
        },
        {
            'nome': 'CyberDragons',
            'lider': 'Amanda Ribeiro',
            'descricao': 'Novatos promissores',
            'integrantes': ['Amanda Ribeiro', 'Thiago Pereira', 'Larissa Gomes', 'Felipe Araújo', 'Isabela Nunes'],
            'modalidades': [1, 2, 4]  # Seguidor, Labirinto e Resgate
        },
        {
            'nome': 'RoboKings',
            'lider': 'Marcos Vieira',
            'descricao': 'Campeões regionais 2024',
            'integrantes': ['Marcos Vieira', 'Paula Castro', 'Diego Barbosa'],
            'modalidades': [0, 3]  # Sumô e Cabo de Guerra
        },
        {
            'nome': 'SmartBots',
            'lider': 'Natália Freitas',
            'descricao': 'Especialistas em IA e sensores',
            'integrantes': ['Natália Freitas', 'André Pinto', 'Carla Moreira', 'Rodrigo Teixeira'],
            'modalidades': [2, 4]  # Labirinto e Resgate
        },
        {
            'nome': 'IronGear',
            'lider': 'Gustavo Ramos',
            'descricao': 'Focados em design e mecânica',
            'integrantes': ['Gustavo Ramos', 'Vanessa Cardoso', 'Leandro Cunha'],
            'modalidades': [0, 1, 3]  # Sumô, Seguidor e Cabo de Guerra
        }
    ]
    
    equipes = []
    for eq_data in equipes_data:
        integrantes_nomes = eq_data.pop('integrantes')
        modalidades_indices = eq_data.pop('modalidades')
        
        equipe = Equipe.objects.create(
            nome=eq_data['nome'],
            lider=eq_data['lider'],
            descricao=eq_data['descricao'],
            status='active'
        )
        
        # Adicionar modalidades
        for idx in modalidades_indices:
            equipe.modalidades.add(modalidades[idx])
        
        # Criar integrantes
        for i, nome in enumerate(integrantes_nomes, 1):
            Integrante.objects.create(
                equipe=equipe,
                nome=nome,
                matricula_id=f"{equipe.id:02d}{i:03d}"
            )
        
        equipes.append(equipe)
        print(f"  ✅ {equipe.nome} ({len(integrantes_nomes)} integrantes)")
    
    return equipes

def criar_competicoes(modalidades, equipes):
    """Cria competições"""
    print("\n🏆 Criando competições...")
    
    hoje = date.today()
    
    competicoes_data = [
        {
            'nome': 'Torneio de Robótica IFBA 2024',
            'data': hoje + timedelta(days=7),
            'descricao': 'Torneio anual de robótica do IFBA',
            'modalidade': modalidades[0],  # Sumô
            'equipes': [equipes[0], equipes[1], equipes[3], equipes[5], equipes[7]],
            'status': 'active',
            'ativa_no_placar': True,
            'rodada_atual_placar': 2
        },
        {
            'nome': 'Desafio Seguidor de Linha 2024',
            'data': hoje + timedelta(days=14),
            'descricao': 'Competição de velocidade e precisão',
            'modalidade': modalidades[1],  # Seguidor
            'equipes': [equipes[0], equipes[2], equipes[3], equipes[4], equipes[7]],
            'status': 'active',
            'ativa_no_placar': False,
            'rodada_atual_placar': 1
        },
        {
            'nome': 'Copa Labirinto',
            'data': hoje + timedelta(days=21),
            'descricao': 'Navegação autônoma em labirinto complexo',
            'modalidade': modalidades[2],  # Labirinto
            'equipes': [equipes[2], equipes[4], equipes[6]],
            'status': 'inactive',
            'ativa_no_placar': False,
            'rodada_atual_placar': 1
        },
        {
            'nome': 'Batalha Cabo de Guerra',
            'data': hoje - timedelta(days=7),
            'descricao': 'Competição de força e tração',
            'modalidade': modalidades[3],  # Cabo de Guerra
            'equipes': [equipes[1], equipes[3], equipes[5], equipes[7]],
            'status': 'inactive',
            'ativa_no_placar': False,
            'rodada_atual_placar': 3
        },
        {
            'nome': 'Missão Resgate 2024',
            'data': hoje + timedelta(days=30),
            'descricao': 'Simulação de resgate em cenário de desastre',
            'modalidade': modalidades[4],  # Resgate
            'equipes': [equipes[4], equipes[6]],
            'status': 'inactive',
            'ativa_no_placar': False,
            'rodada_atual_placar': 1
        }
    ]
    
    competicoes = []
    for comp_data in competicoes_data:
        equipes_participantes = comp_data.pop('equipes')
        
        competicao = Competicao.objects.create(**comp_data)
        
        # Adicionar equipes participantes
        for equipe in equipes_participantes:
            competicao.equipes_participantes.add(equipe)
        
        competicoes.append(competicao)
        print(f"  ✅ {competicao.nome} ({len(equipes_participantes)} equipes)")
    
    return competicoes

def criar_pontuacoes(competicoes):
    """Cria pontuações para as competições"""
    print("\n📊 Criando pontuações...")
    
    import random
    
    total_pontuacoes = 0
    
    for competicao in competicoes:
        if competicao.status == 'active' or competicao.nome == 'Batalha Cabo de Guerra':
            criterios = list(competicao.modalidade.criterios.all())
            
            for rodada in range(1, competicao.rodada_atual_placar + 1):
                for equipe in competicao.equipes_participantes.all():
                    for criterio in criterios:
                        # Gerar pontuação aleatória baseada no critério
                        if 'Tempo' in criterio.nome:
                            valor = random.randint(30, 120)  # Segundos
                        elif 'Vitórias' in criterio.nome or 'Vítimas' in criterio.nome:
                            valor = random.randint(0, 3)
                        else:
                            valor = random.randint(50, 100)
                        
                        Pontuacao.objects.create(
                            competicao=competicao,
                            equipe=equipe,
                            criterio=criterio,
                            rodada=rodada,
                            valor=valor
                        )
                        total_pontuacoes += 1
    
    print(f"  ✅ {total_pontuacoes} pontuações criadas")

def criar_votos(competicoes):
    """Cria votos públicos"""
    print("\n🗳️  Criando votos públicos...")
    
    import random
    
    # Votar apenas na competição ativa no placar
    competicao_ativa = next((c for c in competicoes if c.ativa_no_placar), None)
    
    if competicao_ativa:
        total_votos = 0
        for equipe in competicao_ativa.equipes_participantes.all():
            # Número aleatório de votos por equipe
            num_votos = random.randint(5, 50)
            for _ in range(num_votos):
                VotoPublico.objects.create(
                    competicao=competicao_ativa,
                    equipe=equipe
                )
                total_votos += 1
        
        print(f"  ✅ {total_votos} votos criados para '{competicao_ativa.nome}'")
    else:
        print("  ⚠️  Nenhuma competição ativa no placar")

def main():
    """Função principal"""
    print("=" * 60)
    print("🤖 POPULANDO BANCO DE DADOS DO BOTSCORE")
    print("=" * 60)
    
    # Limpar dados antigos
    limpar_dados()
    
    # Criar dados
    modalidades = criar_modalidades()
    equipes = criar_equipes(modalidades)
    competicoes = criar_competicoes(modalidades, equipes)
    criar_pontuacoes(competicoes)
    criar_votos(competicoes)
    
    print("\n" + "=" * 60)
    print("✅ BANCO DE DADOS POPULADO COM SUCESSO!")
    print("=" * 60)
    print(f"\n📊 Resumo:")
    print(f"  • {Modalidade.objects.count()} modalidades")
    print(f"  • {Criterio.objects.count()} critérios")
    print(f"  • {Equipe.objects.count()} equipes")
    print(f"  • {Integrante.objects.count()} integrantes")
    print(f"  • {Competicao.objects.count()} competições")
    print(f"  • {Pontuacao.objects.count()} pontuações")
    print(f"  • {VotoPublico.objects.count()} votos públicos")
    print(f"\n🎯 Competição ativa no placar:")
    comp_ativa = Competicao.objects.filter(ativa_no_placar=True).first()
    if comp_ativa:
        print(f"  • {comp_ativa.nome}")
        print(f"  • Modalidade: {comp_ativa.modalidade.nome}")
        print(f"  • Rodada atual: {comp_ativa.rodada_atual_placar}")
        print(f"  • Equipes: {comp_ativa.equipes_participantes.count()}")
    
    print("\n🚀 Pronto para testar o app Android!")
    print("=" * 60)

if __name__ == '__main__':
    main()
