# Arquivo: core/api_urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .api_views import (
    LoginAPIView, RegisterAPIView, DashboardAPIView,
    ModalidadeViewSet, EquipeViewSet, CompeticaoViewSet,
    PontuacaoViewSet, VotoPublicoViewSet,
    InstituicaoViewSet, PartidaViewSet, PenalidadeViewSet
    # InstituicaoViewSet, PartidaViewSet, PenalidadeViewSet,
    # PalpiteViewSet, DesafioViewSet, PatrocinadorViewSet,
    # SumulaViewSet, CertificadoViewSet, AuditLogViewSet,
    # MarketplaceViewSet, RelatoriosAPIView, RadarChartAPIView
)

# Router para ViewSets
router = DefaultRouter()
router.register(r'modalidades', ModalidadeViewSet, basename='modalidade')
router.register(r'equipes', EquipeViewSet, basename='equipe')
router.register(r'competicoes', CompeticaoViewSet, basename='competicao')
router.register(r'pontuacoes', PontuacaoViewSet, basename='pontuacao')
router.register(r'votos', VotoPublicoViewSet, basename='voto')

# Novos endpoints
router.register(r'instituicoes', InstituicaoViewSet, basename='instituicao')
router.register(r'partidas', PartidaViewSet, basename='partida')
router.register(r'penalidades', PenalidadeViewSet, basename='penalidade')
# router.register(r'palpites', PalpiteViewSet, basename='palpite')
# router.register(r'desafios', DesafioViewSet, basename='desafio')
# router.register(r'patrocinadores', PatrocinadorViewSet, basename='patrocinador')

# Funcionalidades prioritárias (comentadas até os modelos serem criados)
# router.register(r'sumulas', SumulaViewSet, basename='sumula')
# router.register(r'certificados', CertificadoViewSet, basename='certificado')
# router.register(r'audit-logs', AuditLogViewSet, basename='auditlog')
# router.register(r'marketplace', MarketplaceViewSet, basename='marketplace')

urlpatterns = [
    # Autenticação
    path('auth/login/', LoginAPIView.as_view(), name='api_login'),
    path('auth/register/', RegisterAPIView.as_view(), name='api_register'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    
    # Dashboard
    path('dashboard/', DashboardAPIView.as_view(), name='api_dashboard'),
    
    # Relatórios e Gráficos (comentados até serem implementados)
    # path('relatorios/instituicao/<int:instituicao_id>/', RelatoriosAPIView.as_view(), name='api_relatorios'),
    # path('radar-chart/equipe/<int:equipe_id>/', RadarChartAPIView.as_view(), name='api_radar_chart'),
    
    # Rotas dos ViewSets
    path('', include(router.urls)),
]
