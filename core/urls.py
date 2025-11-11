# Arquivo: core/urls.py

from django.urls import path
from . import views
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

    # --- URLs de CRUD Modalidade ---
    path('admin/modalidades/criar/', views.modalidade_criar, name='modalidade_criar'),
    path('admin/modalidades/detalhes/<int:mod_id>/', views.modalidade_detalhes, name='modalidade_detalhes'),
    path('admin/modalidades/editar/<int:mod_id>/', views.modalidade_editar, name='modalidade_editar'),
    path('admin/modalidades/regras/detalhes/<int:mod_id>/', views.modalidade_regras_detalhes, name='modalidade_regras_detalhes'),
    path('admin/modalidades/regras/salvar/<int:mod_id>/', views.modalidade_regras_salvar, name='modalidade_regras_salvar'),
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

    # --- URLs de API Pública ---
    path('api/placar/dados-atuais/', views.api_dados_placar_publico, name='api_dados_placar_publico'),
    path('api/votacao/dados/', views.api_dados_votacao, name='api_dados_votacao'), # NOVA
    path('api/votacao/registrar/', views.api_registrar_voto, name='api_registrar_voto'), # NOVA
]