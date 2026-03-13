import random
from core.models import Partida, Competicao, Inspecao

class BracketGenerator:
    @staticmethod
    def gerar_mata_mata(competicao):
        """
        Gera uma chave de eliminação simples (Single Elimination).
        Suporta potências de 2 (2, 4, 8, 16, 32).
        Se o número de equipes não for potência de 2, adiciona "Byes" (isenções) automaticamente.
        """
        # Limpar partidas existentes
        Partida.objects.filter(competicao=competicao).delete()
        
        # RN-006: Apenas equipes com inspeção APROVADA podem participar
        # Buscamos IDs das equipes aprovadas nesta competicao
        equipes_aprovadas_ids = Inspecao.objects.filter(
            competicao=competicao, 
            status='aprovado'
        ).values_list('equipe_id', flat=True)
        
        equipes = list(competicao.equipes_participantes.filter(id__in=equipes_aprovadas_ids))
        
        # Opcional: Levantar erro se houver discrepância?
        # Por enquanto, apenas filtramos. Se a lista ficar vazia, retornamos erro abaixo.
        
        random.shuffle(equipes) # Embaralhar para sorteio inicial
        
        num_equipes = len(equipes)
        if num_equipes < 2:
            return False, "Número insuficiente de equipes para mata-mata."
            
        # Encontrar a potência de 2 superior mais próxima (bracket size)
        bracket_size = 1
        while bracket_size < num_equipes:
            bracket_size *= 2
            
        # Calcular número de "Byes" (vagas livres na primeira rodada)
        num_byes = bracket_size - num_equipes
        
        # Preencher a lista com None para os Byes
        # Estratégia simples: adicionar Byes no final (pode ser melhorado para distribuir)
        bracket_slots = equipes + [None] * num_byes
        
        # Gerar a árvore
        # Total de partidas = bracket_size - 1
        # Mas precisamos gerar nível por nível para ligar as próximas partidas
        
        rounds = []
        current_round_size = bracket_size // 2
        round_num = 1
        
        # Estrutura para guardar as instâncias de Partida e poder linkar depois
        # round_matches[rodada] = [Partida1, Partida2, ...]
        round_matches_map = {} 
        
        match_counter = 1
        
        # Simulação para criar a estrutura da árvore (partidas vazias primeiro)
        # Vamos criar "de trás para frente" ou "de frente para trás"?
        # "De frente para trás" (Rodada 1 (Oitavas) -> Rodada 2 (Quartas) -> ...) 
        # facilita preencher os times, mas dificulta linkar o `proxima_partida`.
        # Vamos criar TODAS as partidas primeiro, depois linkar.
        
        total_matches = bracket_size - 1
        created_matches = []
        
        # Criar objetos Partida (ainda sem links)
        # Ex: 8 times -> 4 jogos R1, 2 jogos R2, 1 jogo R3 (Final)
        
        matches_per_round = current_round_size
        r_num = 1
        
        while matches_per_round >= 1:
            round_matches_map[r_num] = []
            for _ in range(matches_per_round):
                p = Partida.objects.create(
                    competicao=competicao,
                    rodada=r_num,
                    numero_partida=match_counter,
                    equipe_a=None,
                    equipe_b=None
                )
                round_matches_map[r_num].append(p)
                match_counter += 1
                created_matches.append(p)
            
            matches_per_round //= 2
            r_num += 1
            
        # Agora linkar as partidas (Next Match)
        # A partida N da Rodada R alimenta a partida N//2 da Rodada R+1
        # Ex: R1 Jogo 0 e R1 Jogo 1 -> R2 Jogo 0
        
        num_rounds = r_num - 1
        
        for r in range(1, num_rounds):
            current_level_matches = round_matches_map[r]
            next_level_matches = round_matches_map[r+1]
            
            for i, match in enumerate(current_level_matches):
                # Encontra a partida de destino na próxima rodada
                # Índice i mapeia para índice i // 2
                target_match_index = i // 2
                if target_match_index < len(next_level_matches):
                    target_match = next_level_matches[target_match_index]
                    match.proxima_partida = target_match
                    match.save()
                    
        # Agora preencher a Rodada 1 com as equipes
        first_round_matches = round_matches_map[1]
        
        for i, match in enumerate(first_round_matches):
            slot_a_idx = i * 2
            slot_b_idx = i * 2 + 1
            
            team_a = bracket_slots[slot_a_idx]
            team_b = bracket_slots[slot_b_idx]
            
            match.equipe_a = team_a
            match.equipe_b = team_b
            
            # Lógica para BYE: Se um time enfrenta "None", ele avança automaticamente
            if team_a and not team_b:
                match.vencedor = team_a
                match.status = 'finalizada'
                match.detalhes_resultado = "BYE"
                # Avançar para próxima
                if match.proxima_partida:
                    # Precisamos saber se ele entra como Equipe A ou Equipe B na próxima
                    # Isso depende se este 'match' é par ou impar na lista da rodada
                    # Mas simplificando: o servico de atualizar chave cuidaria disso.
                    # Vamos fazer manual aqui para o estado inicial.
                    next_p = match.proxima_partida
                    # Veremos se este match é o 'filho' da esquerda ou direita (par ou impar)
                    # Mas como não temos back-reference facil aqui sem consulta...
                    # Vamos usar id: se match.id é menor que o vizinho...
                    pass 
            elif not team_a and team_b: # Raro, mas possivel dependendo do shuffle
                 match.vencedor = team_b
                 match.status = 'finalizada'
                 match.detalhes_resultado = "BYE"
            
            match.save()
            
        # Trigger update chain para propagar os BYEs
        BracketGenerator.atualizar_fluxo_mata_mata(competicao)
            
        return True, f"Chave Mata-mata gerada com {bracket_size} slots e {total_matches} partidas."

    @staticmethod
    def atualizar_fluxo_mata_mata(competicao):
        """
        Percorre a chave e avança os vencedores para a próxima fase.
        Pode ser chamado após cada resultado de partida.
        """
        partidas = Partida.objects.filter(competicao=competicao).order_by('rodada', 'numero_partida')
        
        # Mapa de partidas por ID para acesso rápido
        partidas_map = {p.id: p for p in partidas}
        
        # Recarregar objetos para ter dados frescos? Melhor iterar com cuidado.
        # Vamos iterar por rodada
        
        # Agrupar por rodada
        rounds = {}
        for p in partidas:
            if p.rodada not in rounds: rounds[p.rodada] = []
            rounds[p.rodada].append(p)
            
        sorted_rounds = sorted(rounds.keys())
        
        for r in sorted_rounds:
            for match in rounds[r]:
                if match.status == 'finalizada' and match.vencedor and match.proxima_partida:
                    next_match = partidas_map.get(match.proxima_partida.id)
                    if not next_match: continue
                    
                    # Decidir se preenche slot A ou B
                    # A partida atual é 'filha' de quem?
                    # Podemos verificar quem está linkado a proxima_match
                    # Query simples: Quem aponta para next_match?
                    feeders = Partida.objects.filter(proxima_partida=next_match).order_by('numero_partida')
                    
                    # Geralmente são 2 feeders. O de menor ID (ou num_partida) é o A, o maior é o B.
                    if len(feeders) == 2:
                        if match.id == feeders[0].id:
                            next_match.equipe_a = match.vencedor
                        else:
                            next_match.equipe_b = match.vencedor
                    elif len(feeders) == 1:
                        # Should be A default? Or Single feeder logic?
                        next_match.equipe_a = match.vencedor
                        
                    next_match.save()

    @staticmethod
    def gerar_pontos_corridos(competicao):
        """
        Gera partidas todos-contra-todos (Round Robin).
        Algoritmo de 'Circle Method'.
        """
        Partida.objects.filter(competicao=competicao).delete()
        equipes = list(competicao.equipes_participantes.all())
        random.shuffle(equipes)
        
        if len(equipes) % 2 != 0:
            equipes.append(None) # Dummy team for bye
            
        num_equipes = len(equipes)
        num_rodadas = num_equipes - 1
        matches_per_round = num_equipes // 2
        
        match_counter = 1
        
        for r in range(num_rodadas):
            rodada_num = r + 1
            for i in range(matches_per_round):
                t1 = equipes[i]
                t2 = equipes[num_equipes - 1 - i]
                
                if t1 is not None and t2 is not None:
                    Partida.objects.create(
                        competicao=competicao,
                        rodada=rodada_num,
                        numero_partida=match_counter,
                        equipe_a=t1,
                        equipe_b=t2
                    )
                    match_counter += 1
            
            # Rotacionar lista (mantendo o primeiro fixo)
            # [0, 1, 2, 3] -> fix 0, rotate [1,2,3] -> [0, 3, 1, 2]
            equipes = [equipes[0]] + [equipes[-1]] + equipes[1:-1]
            
        return True, f"Tabela de Pontos Corridos gerada com {num_rodadas} rodadas."
