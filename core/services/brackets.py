
import math
from ..models import Partida, Equipe

def gerar_chaves(competicao):
    """
    Gera as partidas da competição baseada no tipo_chave.
    """
    # Limpar partidas existentes (CUIDADO: Isso reseta o torneio)
    Partida.objects.filter(competicao=competicao).delete()

    equipes = list(competicao.equipes_participantes.all().order_by('?')) # Randomiza seeds
    num_equipes = len(equipes)
    
    if num_equipes < 2:
        return {"error": "Número insuficiente de equipes"}

    if competicao.tipo_chave == 'mata_mata':
        return gerar_mata_mata(competicao, equipes)
    elif competicao.tipo_chave == 'pontos_corridos':
        return gerar_pontos_corridos(competicao, equipes)
    
    return {"error": "Tipo de chave não suportado"}

def gerar_mata_mata(competicao, equipes):
    num_equipes = len(equipes)
    # Próxima potência de 2
    tamanho_chave = 2 ** math.ceil(math.log2(num_equipes))
    num_byes = tamanho_chave - num_equipes
    
    # Adiciona Byes (None)
    # Distribuir Byes: Geralmente dados aos seeds mais altos, mas aqui é aleatório.
    # Vamos adicionar no final por simplicidade ou intercalar?
    # Simples: Byes nas primeiras posições (seeds 1, 2...) passam direto?
    # Não, tradicionalmente quem joga com Bye passa.
    # Vamos preencher a lista de inscritos até ter tamanho_chave
    
    bracket_slots = equipes[:]
    # Para simplificar, vamos adicionar None para completar
    for _ in range(num_byes):
        bracket_slots.append(None)
    
    # Rodada 1 (Oitavas, Quartas etc)
    matchups = []
    # Logica de pareamento: 1 vs N, 2 vs N-1...
    # Ou sequencial: 1 vs 2, 3 vs 4...
    # Vamos usar sequencial da lista randomizada
    
    # A lista bracket_slots tem tamanho 2^N.
    # Ex: 4 times -> [A, B, C, D]. Jogos: A vs B, C vs D.
    # Ex: 3 times -> 4 slots -> [A, B, C, Byte]. Jogos: A vs B, C vs Bye (C passa).
    
    # Criar objetos Partida para a Rodada 1
    num_jogos_r1 = tamanho_chave // 2
    rodada = 1
    partidas_r1 = []
    
    partida_num = 1
    for i in range(0, tamanho_chave, 2):
        eq_a = bracket_slots[i]
        eq_b = bracket_slots[i+1]
        
        # Se ambos forem None, ignora (não deve acontecer se logica bye tiver certa)
        if eq_a is None and eq_b is None:
            continue
            
        p = Partida(
            competicao=competicao,
            rodada=rodada,
            numero_partida=partida_num,
            equipe_a=eq_a,
            equipe_b=eq_b,
            status='agendada'
        )
        
        # Bye handling
        if eq_b is None and eq_a:
            p.vencedor = eq_a
            p.status = 'finalizada'
            p.detalhes_resultado = "Vitória por WO (Bye)"
        elif eq_a is None and eq_b:
             p.vencedor = eq_b
             p.status = 'finalizada'
             p.detalhes_resultado = "Vitória por WO (Bye)"
             
        p.save()
        partidas_r1.append(p)
        partida_num += 1
        
    # Gerar rodadas subsequentes (estrutura da árvore)
    # Se rodada 1 teve N jogos, rodada 2 tem N/2.
    # Partida J da rodada R gera vencedor para Partida K da rodada R+1.
    # Qual a relação entre J e K?
    # Jogo 1 e Jogo 2 da R1 -> Jogo 1 da R2.
    # Jogo 3 e Jogo 4 da R1 -> Jogo 2 da R2.
    # Formula: Jogo N da Rodada R alimenta Jogo ceil(N/2) da Rodada R+1.
    # Se N é impar, vai pro slot A. Se par, slot B.
    
    rodadas_restantes = int(math.log2(tamanho_chave)) - 1
    partidas_atuais = partidas_r1
    
    num_partida_global = tamanho_chave // 2 + 1 # Continua a contagem
    
    next_round_matches = []
    
    current_round_objs = partidas_r1
    
    for r in range(2, int(math.log2(tamanho_chave)) + 2): # Rodadas 2 até Final
        num_jogos_rodada = len(current_round_objs) // 2
        if num_jogos_rodada == 0:
            break
            
        next_round_objs = []
        
        for i in range(0, len(current_round_objs), 2):
            jogo_origem_a = current_round_objs[i]
            jogo_origem_b = current_round_objs[i+1]
            
            nova_partida = Partida.objects.create(
                competicao=competicao,
                rodada=r,
                numero_partida=num_partida_global,
                status='agendada'
            )
            
            # Linkar origem
            jogo_origem_a.proxima_partida = nova_partida
            jogo_origem_a.save()
            jogo_origem_b.proxima_partida = nova_partida
            jogo_origem_b.save()
            
            # Se jogo de origem já teve vencedor (Bye), avança ele
            if jogo_origem_a.vencedor:
                nova_partida.equipe_a = jogo_origem_a.vencedor
            if jogo_origem_b.vencedor:
                nova_partida.equipe_b = jogo_origem_b.vencedor
            
            nova_partida.save()
            next_round_objs.append(nova_partida)
            num_partida_global += 1
            
        current_round_objs = next_round_objs
        
    return {"message": "Chaveamento gerado com sucesso"}

def gerar_pontos_corridos(competicao, equipes):
    # Round Robin simples
    # Algoritmo de rodízio
    if len(equipes) % 2 != 0:
        equipes.append(None) # Bye
    
    num_equipes = len(equipes)
    num_rodadas = num_equipes - 1
    metade = num_equipes // 2
    
    partida_num = 1
    
    for rodada in range(1, num_rodadas + 1):
        for i in range(metade):
            t1 = equipes[i]
            t2 = equipes[num_equipes - 1 - i]
            
            if t1 is not None and t2 is not None:
                Partida.objects.create(
                    competicao=competicao,
                    rodada=rodada,
                    numero_partida=partida_num,
                    equipe_a=t1,
                    equipe_b=t2,
                    status='agendada'
                )
                partida_num += 1
                
        # Rotacionar lista (mantendo fixo o primeiro elemento)
        equipes = [equipes[0]] + [equipes[-1]] + equipes[1:-1]
        
    return {"message": "Tabela de pontos corridos gerada"}
