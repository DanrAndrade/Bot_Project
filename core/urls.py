# Arquivo: core/urls.py

from django.urls import path
from . import views, api_views
from rest_framework.routers import DefaultRouter
# Importar views de autenticação do Django
from django.contrib.auth import views as auth_views

app_name = 'core'

urlpatterns = [
    # --- Páginas Públicas ---
    path('', views.view_index_publica, name='index_publica'),
    path('placar/', views.view_placar_publico, name='placar_publico'),
    path('voto/', views.view_voto_publico, name='voto_publico'),
    path('telao/', views.view_telao_publico, name='telao_publico'),


    # --- Autenticação ---
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Password Reset URLs
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='password_reset.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),

    # --- URLs de Renderização de Página (ADMIN) ---
    path('admin/dashboard/', views.view_admin_shell, name='admin_shell'),
    path('admin/competicoes/', views.view_gerenciar_competicoes, name='gerenciar_competicoes'),
    path('admin/dashboard-content/', views.view_dashboard_content, name='dashboard_content'),
    path('admin/modalidades/', views.view_gerenciar_modalidades, name='gerenciar_modalidades'),
    path('admin/equipes/', views.view_gerenciar_equipes, name='gerenciar_equipes'),
    path('admin/pontos/', views.view_lancar_pontos, name='lancar_pontos'),

    # --- URLs de CRUD Competição ---
    path('admin/competicoes/criar/', views.competicao_criar, name='competicao_criar'),
    path('admin/competicoes/deletar/<int:comp_id>/', views.competicao_deletar, name='competicao_deletar'),
    path('admin/competicoes/toggle-status/<int:comp_id>/', views.competicao_toggle_status, name='competicao_toggle_status'),
    path('admin/competicoes/detalhes/<int:comp_id>/', views.competicao_detalhes, name='competicao_detalhes'),
    path('admin/competicoes/editar/<int:comp_id>/', views.competicao_editar, name='competicao_editar'),
    path('admin/competicoes/parametros/detalhes/<int:comp_id>/', views.competicao_parametros_detalhes, name='competicao_parametros_detalhes'),
    path('admin/competicoes/parametros/salvar/<int:comp_id>/', views.competicao_parametros_salvar, name='competicao_parametros_salvar'),
    path('admin/competicoes/chaves/<int:comp_id>/', views.view_gerenciar_chaves, name='gerenciar_chaves'),
    path('admin/competicoes/chaves/gerar/<int:comp_id>/', views.competicao_gerar_chaves, name='competicao_gerar_chaves'),
    path('api/competicoes/chaves/<int:comp_id>/', views.api_chaves_detalhes, name='api_chaves_detalhes'),
    path('api/partidas/<int:partida_id>/resultado/', views.api_partida_resultado, name='api_partida_resultado'),
    path('api/partidas/<int:partida_id>/penalidade/', views.api_partida_penalidade, name='api_partida_penalidade'),

    # --- URLs de CRUD Modalidade ---
    path('admin/modalidades/criar/', views.modalidade_criar, name='modalidade_criar'),
    path('admin/modalidades/detalhes/<int:mod_id>/', views.modalidade_detalhes, name='modalidade_detalhes'),
    path('admin/modalidades/editar/<int:mod_id>/', views.modalidade_editar, name='modalidade_editar'),
    path('admin/modalidades/regras/detalhes/<int:mod_id>/', views.modalidade_regras_detalhes, name='modalidade_regras_detalhes'),
    path('admin/modalidades/regras/salvar/<int:mod_id>/', views.modalidade_regras_salvar, name='modalidade_regras_salvar'),

    # --- URLs de CRUD Instituição (Fase 1) ---
    path('admin/instituicoes/', views.view_gerenciar_instituicoes, name='gerenciar_instituicoes'),
    path('admin/instituicoes/criar/', views.instituicao_criar, name='instituicao_criar'),
    path('admin/instituicoes/detalhes/<int:inst_id>/', views.instituicao_detalhes, name='instituicao_detalhes'),
    path('admin/instituicoes/editar/<int:inst_id>/', views.instituicao_editar, name='instituicao_editar'),
    path('admin/instituicoes/deletar/<int:inst_id>/', views.instituicao_deletar, name='instituicao_deletar'),
    path('admin/modalidades/criterios/detalhes/<int:mod_id>/', views.modalidade_criterios_detalhes, name='modalidade_criterios_detalhes'),
    path('admin/modalidades/criterios/salvar/<int:mod_id>/', views.modalidade_criterios_salvar, name='modalidade_criterios_salvar'),
    path('admin/modalidades/deletar/<int:mod_id>/', views.modalidade_deletar, name='modalidade_deletar'),

    # --- URLs de CRUD Equipe ---
    path('admin/equipes/criar/', views.equipe_criar, name='equipe_criar'),
    path('admin/equipes/detalhes/<int:equipe_id>/', views.equipe_detalhes, name='equipe_detalhes'),
    path('admin/equipes/editar/<int:equipe_id>/', views.equipe_editar, name='equipe_editar'),
    path('admin/equipes/integrantes/detalhes/<int:equipe_id>/', views.equipe_integrantes_detalhes, name='equipe_integrantes_detalhes'),
    path('admin/equipes/integrantes/salvar/<int:equipe_id>/', views.equipe_integrantes_salvar, name='equipe_integrantes_salvar'),
    path('admin/equipes/deletar/<int:equipe_id>/', views.equipe_deletar, name='equipe_deletar'),
    path('admin/equipes/assoc-modalidades/detalhes/<int:equipe_id>/', views.equipe_assoc_modalidades_detalhes, name='equipe_assoc_modalidades_detalhes'),
    path('admin/equipes/assoc-modalidades/salvar/<int:equipe_id>/', views.equipe_assoc_modalidades_salvar, name='equipe_assoc_modalidades_salvar'),

    # --- URLs para Lançar Pontos ---
    path('admin/pontos/detalhes/<int:comp_id>/', views.pontuacao_detalhes, name='pontuacao_detalhes'),
    path('admin/pontos/salvar/<int:comp_id>/', views.pontuacao_salvar_todos, name='pontuacao_salvar_todos'),
    path('admin/pontos/set-placar-status/<int:comp_id>/', views.competicao_set_placar_status, name='competicao_set_placar_status'),
    path('admin/pontos/set-placar-rodada/<int:comp_id>/', views.competicao_set_placar_rodada, name='competicao_set_placar_rodada'),

    # --- Mocks para Manual ---
    path('admin/mocks/inspecao/', views.view_mock_inspecao, name='mock_inspecao'),
    path('admin/mocks/desafios/', views.view_mock_desafios, name='mock_desafios'),
    path('admin/mocks/streaming/', views.view_mock_streaming, name='mock_streaming'),
    path('admin/mocks/palpites/', views.view_mock_palpites, name='mock_palpites'),
    path('admin/mocks/certificados/', views.view_mock_certificados, name='mock_certificados'),
    path('admin/mocks/patrocinadores/', views.view_mock_patrocinadores, name='mock_patrocinadores'),
    path('admin/mocks/marketplace/', views.view_mock_marketplace, name='mock_marketplace'),
    path('admin/mocks/relatorios/', views.view_mock_relatorios, name='mock_relatorios'),
    path('admin/mocks/radar/', views.view_mock_radar, name='mock_radar'),
    # Direct mappings requested by user
    path('relatorios.html', views.view_mock_relatorios),
    path('radar_chart.html', views.view_mock_radar),
    path('api/placar/dados/', views.api_dados_placar_publico, name='api_dados_placar_publico'),
    path('api/votacao/dados/', views.api_dados_votacao, name='api_dados_votacao'),
    path('api/votacao/registrar/', views.api_registrar_voto, name='api_registrar_voto'),
]

# --- Rotas da API (DRF) ---
router = DefaultRouter()
router.register(r'api/mobile/modalidades', api_views.ModalidadeViewSet)
router.register(r'api/mobile/equipes', api_views.EquipeViewSet)
router.register(r'api/mobile/competicoes', api_views.CompeticaoViewSet)
router.register(r'api/mobile/instituicoes', api_views.InstituicaoViewSet)
router.register(r'api/mobile/partidas', api_views.PartidaViewSet)
router.register(r'api/mobile/penalidades', api_views.PenalidadeViewSet)
router.register(r'api/mobile/sumulas', api_views.SumulaViewSet)
router.register(r'api/mobile/pontuacoes', api_views.PontuacaoViewSet)
router.register(r'api/mobile/votos', api_views.VotoPublicoViewSet)
router.register(r'api/mobile/marketplace', api_views.AnuncioMarketplaceViewSet)
router.register(r'api/mobile/palpites', api_views.PalpiteViewSet)
router.register(r'api/mobile/desafios', api_views.DesafioViewSet)
router.register(r'api/mobile/patrocinadores', api_views.PatrocinadorViewSet)
router.register(r'api/mobile/certificados', api_views.CertificadoViewSet)

urlpatterns += router.urls
# Adicionar rotas de Auth JWT
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
urlpatterns += [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/register/', api_views.RegisterAPIView.as_view(), name='api_register'),
    path('api/dashboard/', api_views.DashboardAPIView.as_view(), name='api_dashboard'),
]