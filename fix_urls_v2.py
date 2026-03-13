import os

# Conteúdo do arquivo urls.py
urls_content = '''from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from . import api_views

app_name = 'core'

urlpatterns = [
    path('', views.view_index_publica, name='index_publica'),
    path('placar/', views.view_placar_publico, name='placar_publico'),
    path('voto/', views.view_voto_publico, name='voto_publico'),
    path('telao/', views.view_telao_publico, name='telao_publico'),
    path('marketplace/', views.view_marketplace, name='marketplace'),
    path('palpites/', views.view_palpites, name='palpites'),
    path('desafios/', views.view_desafios, name='desafios'),
    path('relatorios/', views.view_relatorios, name='relatorios'),
    path('mapa/', views.view_mapa, name='mapa'),
    path('radar-chart/', views.view_radar_chart, name='radar_chart'),
    path('sumula/<int:partida_id>/', views.view_sumula, name='sumula'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
    path('api/login/', api_views.custom_login_view, name='api_login'),
    path('api/logout/', api_views.custom_logout_view, name='api_logout'),
    path('admin/dashboard/', views.view_admin_shell, name='admin_shell'),
    path('admin/competicoes/', views.view_gerenciar_competicoes, name='gerenciar_competicoes'),
    path('admin/dashboard-content/', views.view_dashboard_content, name='dashboard_content'),
    path('admin/modalidades/', views.view_gerenciar_modalidades, name='gerenciar_modalidades'),
    path('admin/equipes/', views.view_gerenciar_equipes, name='gerenciar_equipes'),
    path('admin/pontos/', views.view_lancar_pontos, name='lancar_pontos'),
    path('admin/competicoes/criar/', views.competicao_criar, name='competicao_criar'),
    path('admin/competicoes/deletar/<int:comp_id>/', views.competicao_deletar, name='competicao_deletar'),
    path('admin/competicoes/toggle-status/<int:comp_id>/', views.competicao_toggle_status, name='competicao_toggle_status'),
    path('admin/competicoes/detalhes/<int:comp_id>/', views.competicao_detalhes, name='competicao_detalhes'),
    path('admin/competicoes/editar/<int:comp_id>/', views.competicao_editar, name='competicao_editar'),
    path('admin/competicoes/parametros/detalhes/<int:comp_id>/', views.competicao_parametros_detalhes, name='competicao_parametros_detalhes'),
    path('admin/competicoes/parametros/salvar/<int:comp_id>/', views.competicao_parametros_salvar, name='competicao_parametros_salvar'),
    path('admin/competicoes/<int:comp_id>/gerar-chaves/', views.competicao_gerar_chaves, name='competicao_gerar_chaves'),
    path('admin/competicoes/<int:comp_id>/chaves-confrontos/', views.api_chaves_detalhes, name='api_chaves_detalhes'),
    path('admin/competicoes/<int:comp_id>/chaves/', views.view_visualizar_chaves, name='competicao_visualizar_chaves'),
    path('admin/modalidades/criar/', views.modalidade_criar, name='modalidade_criar'),
    path('admin/modalidades/detalhes/<int:mod_id>/', views.modalidade_detalhes, name='modalidade_detalhes'),
    path('admin/modalidades/editar/<int:mod_id>/', views.modalidade_editar, name='modalidade_editar'),
    path('admin/modalidades/regras/detalhes/<int:mod_id>/', views.modalidade_regras_detalhes, name='modalidade_regras_detalhes'),
    path('admin/modalidades/regras/salvar/<int:mod_id>/', views.modalidade_regras_salvar, name='modalidade_regras_salvar'),
    path('admin/modalidades/criterios/detalhes/<int:mod_id>/', views.modalidade_criterios_detalhes, name='modalidade_criterios_detalhes'),
    path('admin/modalidades/criterios/salvar/<int:mod_id>/', views.modalidade_criterios_salvar, name='modalidade_criterios_salvar'),
    path('admin/modalidades/deletar/<int:mod_id>/', views.modalidade_deletar, name='modalidade_deletar'),
    path('admin/equipes/criar/', views.equipe_criar, name='equipe_criar'),
    path('admin/equipes/detalhes/<int:equipe_id>/', views.equipe_detalhes, name='equipe_detalhes'),
    path('admin/equipes/editar/<int:equipe_id>/', views.equipe_editar, name='equipe_editar'),
    path('admin/equipes/integrantes/detalhes/<int:equipe_id>/', views.equipe_integrantes_detalhes, name='equipe_integrantes_detalhes'),
    path('admin/equipes/integrantes/salvar/<int:equipe_id>/', views.equipe_integrantes_salvar, name='equipe_integrantes_salvar'),
    path('admin/equipes/deletar/<int:equipe_id>/', views.equipe_deletar, name='equipe_deletar'),
    path('admin/equipes/assoc-modalidades/detalhes/<int:equipe_id>/', views.equipe_assoc_modalidades_detalhes, name='equipe_assoc_modalidades_detalhes'),
    path('admin/equipes/assoc-modalidades/salvar/<int:equipe_id>/', views.equipe_assoc_modalidades_salvar, name='equipe_assoc_modalidades_salvar'),
    path('admin/instituicoes/', views.view_gerenciar_instituicoes, name='gerenciar_instituicoes'),
    path('admin/instituicoes/criar/', views.instituicao_criar, name='instituicao_criar'),
    path('admin/instituicoes/detalhes/<int:inst_id>/', views.instituicao_detalhes, name='instituicao_detalhes'),
    path('admin/instituicoes/editar/<int:inst_id>/', views.instituicao_editar, name='instituicao_editar'),
    path('admin/instituicoes/deletar/<int:inst_id>/', views.instituicao_deletar, name='instituicao_deletar'),
    path('admin/inspecao/', views.view_inspecao, name='inspecao_dashboard'),
    path('admin/pontos/detalhes/<int:comp_id>/', views.pontuacao_detalhes, name='pontuacao_detalhes'),
    path('admin/pontos/salvar/<int:comp_id>/', views.pontuacao_salvar_todos, name='pontuacao_salvar_todos'),
    path('admin/pontos/set-placar-status/<int:comp_id>/', views.competicao_set_placar_status, name='competicao_set_placar_status'),
    path('admin/pontos/set-placar-rodada/<int:comp_id>/', views.competicao_set_placar_rodada, name='competicao_set_placar_rodada'),
    path('api/placar/dados-atuais/', views.api_dados_placar_publico, name='api_dados_placar_publico'),
    path('api/votacao/dados/', views.api_dados_votacao, name='api_dados_votacao'),
    path('api/votacao/registrar/', views.api_registrar_voto, name='api_registrar_voto'),
    path('api/inspecao/registrar/', views.api_registrar_inspecao, name='api_registrar_inspecao'),
    path('api/penalidade/registrar/', views.api_registrar_penalidade, name='api_registrar_penalidade'),
]
'''

# Remove o arquivo antigo
urls_path = os.path.join('core', 'urls.py')
if os.path.exists(urls_path):
    os.remove(urls_path)
    print(f"Arquivo antigo removido: {urls_path}")

# Cria o novo arquivo com codificação UTF-8 sem BOM
with open(urls_path, 'w', encoding='utf-8', newline='\n') as f:
    f.write(urls_content)

print(f"Arquivo criado: {urls_path}")

# Verifica o arquivo
with open(urls_path, 'rb') as f:
    data = f.read()
    print(f"Tamanho: {len(data)} bytes")
    print(f"Primeiros 50 bytes: {data[:50]}")
    print(f"Tem null bytes: {b'\\x00' in data}")
