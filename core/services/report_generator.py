"""
Serviço de geração de relatórios estatísticos (RF-025)
Gera relatórios consolidados para instituições
"""
from django.db.models import Count, Sum, Avg, Q
from datetime import datetime, timedelta
import json


class ReportGenerator:
    """Gerador de relatórios estatísticos"""
    
    @staticmethod
    def gerar_relatorio_instituicao(instituicao, ano=None):
        """
        Gera relatório anual completo de uma instituição
        
        Args:
            instituicao: Instância de Instituicao
            ano: Ano do relatório (padrão: ano atual)
        
        Returns:
            dict com estatísticas completas
        """
        if ano is None:
            ano = datetime.now().year
        
        from core.models import Competicao, Equipe, Partida, Certificado
        
        # Equipes da instituição
        equipes = instituicao.equipes.all()
        
        # Competições do ano
        competicoes_ano = Competicao.objects.filter(
            data__year=ano,
            equipes_participantes__in=equipes
        ).distinct()
        
        # Estatísticas gerais
        total_equipes = equipes.count()
        total_participacoes = competicoes_ano.count()
        
        # Partidas
        partidas = Partida.objects.filter(
            Q(equipe_a__in=equipes) | Q(equipe_b__in=equipes),
            competicao__data__year=ano
        )
        
        total_partidas = partidas.count()
        vitorias = partidas.filter(vencedor__in=equipes).count()
        taxa_vitoria = (vitorias / total_partidas * 100) if total_partidas > 0 else 0
        
        # Certificados
        certificados = Certificado.objects.filter(
            equipe__in=equipes,
            competicao__data__year=ano
        )
        
        certificados_por_tipo = {}
        for cert in certificados:
            tipo = cert.get_tipo_display()
            certificados_por_tipo[tipo] = certificados_por_tipo.get(tipo, 0) + 1
        
        # Participação por modalidade
        from core.models import Modalidade
        modalidades_stats = {}
        
        for modalidade in Modalidade.objects.all():
            equipes_modalidade = equipes.filter(modalidades=modalidade)
            if equipes_modalidade.exists():
                competicoes_modalidade = competicoes_ano.filter(modalidade=modalidade).count()
                modalidades_stats[modalidade.nome] = {
                    'equipes': equipes_modalidade.count(),
                    'competicoes': competicoes_modalidade
                }
        
        # Desempenho mensal
        desempenho_mensal = []
        for mes in range(1, 13):
            competicoes_mes = competicoes_ano.filter(data__month=mes).count()
            partidas_mes = partidas.filter(competicao__data__month=mes).count()
            vitorias_mes = partidas.filter(
                competicao__data__month=mes,
                vencedor__in=equipes
            ).count()
            
            desempenho_mensal.append({
                'mes': mes,
                'competicoes': competicoes_mes,
                'partidas': partidas_mes,
                'vitorias': vitorias_mes
            })
        
        return {
            'instituicao': instituicao.nome,
            'ano': ano,
            'resumo': {
                'total_equipes': total_equipes,
                'total_participacoes': total_participacoes,
                'total_partidas': total_partidas,
                'vitorias': vitorias,
                'taxa_vitoria': round(taxa_vitoria, 2)
            },
            'certificados': certificados_por_tipo,
            'modalidades': modalidades_stats,
            'desempenho_mensal': desempenho_mensal
        }
    
    @staticmethod
    def gerar_metricas_equipe(equipe):
        """
        Gera métricas de desempenho para gráfico de radar (RF-024)
        
        Args:
            equipe: Instância de Equipe
        
        Returns:
            dict com métricas normalizadas (0-100)
        """
        from core.models import Partida, Pontuacao, VotoPublico, Penalidade
        
        # Partidas da equipe
        partidas = Partida.objects.filter(
            Q(equipe_a=equipe) | Q(equipe_b=equipe)
        )
        
        total_partidas = partidas.count()
        if total_partidas == 0:
            return {
                'taxa_vitoria': 0,
                'pontuacao_media': 0,
                'participacao': 0,
                'popularidade': 0,
                'disciplina': 100
            }
        
        # Taxa de vitória
        vitorias = partidas.filter(vencedor=equipe).count()
        taxa_vitoria = (vitorias / total_partidas * 100) if total_partidas > 0 else 0
        
        # Pontuação média
        pontuacoes = Pontuacao.objects.filter(equipe=equipe)
        if pontuacoes.exists():
            pontuacao_media = pontuacoes.aggregate(Avg('valor'))['valor__avg'] or 0
            # Normalizar para 0-100 (assumindo máximo de 1000 pontos)
            pontuacao_media = min(100, (pontuacao_media / 10))
        else:
            pontuacao_media = 0
        
        # Participação (número de competições)
        from core.models import Competicao
        competicoes = Competicao.objects.filter(equipes_participantes=equipe).count()
        participacao = min(100, competicoes * 10)  # 10 competições = 100%
        
        # Popularidade (votos públicos)
        votos = VotoPublico.objects.filter(equipe=equipe).count()
        popularidade = min(100, votos * 2)  # 50 votos = 100%
        
        # Disciplina (inverso de penalidades)
        penalidades = Penalidade.objects.filter(equipe=equipe).count()
        disciplina = max(0, 100 - (penalidades * 10))  # Cada penalidade reduz 10%
        
        return {
            'taxa_vitoria': round(taxa_vitoria, 2),
            'pontuacao_media': round(pontuacao_media, 2),
            'participacao': round(participacao, 2),
            'popularidade': round(popularidade, 2),
            'disciplina': round(disciplina, 2)
        }
