import os

file_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\botscore\templates\competicoes_v2.html'

correct_content = """{% load static %}
<!DOCTYPE html>
<html lang="pt-BR">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gerenciar Competições</title>
    <link rel="icon" href="{% static 'assets/iconlogo.svg' %}" type="image/svg+xml">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@500;700&display=swap" rel="stylesheet">
    <link href="https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700,900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
    <link rel="stylesheet" href="{% static 'css/competicoes.css' %}">
</head>

<body id="page-body">

    <main>
        <section class="competicoes-section">
            <div class="container">
                <div class="page-header">
                    <div class="title-container">
                        <h1 class="section-title">Gerenciar Competições</h1>
                        <p class="section-subtitle">Crie, edite e organize as competições da plataforma.</p>
                    </div>
                    <div class="actions-container">
                        <button class="action-button primary-button" id="open-create-competition-modal"><i
                                class="fas fa-plus"></i> Nova Competição</button>
                    </div>
                </div>

                <div class="competitions-list-container glass-pane">
                    <div class="table-responsive">
                        <table class="data-table" id="competitions-table"
                            data-delete-url-template="{% url 'core:competicao_deletar' 0 %}"
                            data-toggle-url-template="{% url 'core:competicao_toggle_status' 0 %}"
                            data-details-url-template="{% url 'core:competicao_detalhes' 0 %}"
                            data-edit-url-template="{% url 'core:competicao_editar' 0 %}"
                            data-params-details-url-template="{% url 'core:competicao_parametros_detalhes' 0 %}"
                            data-params-save-url-template="{% url 'core:competicao_parametros_salvar' 0 %}">
                            <thead>
                                <tr>
                                    <th>Nome</th>
                                    <th>Data</th>
                                    <th>Status</th>
                                    <th>Ações</th>
                                </tr>
                            </thead>
                            <tbody id="competitions-table-body">
                                {% for comp in competicoes %}
                                <tr data-id="{{ comp.id }}">
                                    <td data-label="Nome">{{ comp.nome }}</td>
                                    <td data-label="Data">{{ comp.data|date:"d/m/Y" }}</td>
                                    <td data-label="Status">
                                        <span class="status-badge status-{{ comp.status }}">{{ comp.get_status_display }}</span>
                                    </td>
                                    <td class="action-buttons-cell" data-label="Ações">
                                        {% comment %}
                                        <a href="{% url 'core:competicao_visualizar_chaves' comp.id %}"
                                            class="action-icon-button" title="Ver Chaves"><i
                                                class="fas fa-sitemap"></i></a>
                                        {% endcomment %}
                                        <button class="action-icon-button edit-competition-button"
                                            data-id="{{ comp.id }}" title="Editar Competição"><i
                                                class="fas fa-edit"></i></button>
                                        <button class="action-icon-button params-competition-button"
                                            data-id="{{ comp.id }}" title="Definir Parâmetros Detalhados"><i
                                                class="fas fa-cog"></i></button>
                                        <label class="toggle-switch">
                                            <input type="checkbox" class="toggle-status-input" data-id="{{ comp.id }}"
                                                {% if comp.status == 'active' %}checked{% endif %}>
                                            <span class="slider round"></span>
                                        </label>
                                        <button class="action-icon-button delete-competition-button"
                                            data-id="{{ comp.id }}" title="Excluir Competição"><i
                                                class="fas fa-trash-alt"></i></button>
                                    </td>
                                </tr>
                                {% empty %}
                                <tr>
                                    <td colspan="4" style="text-align: center; padding: 20px;">
                                        Nenhuma competição encontrada.
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <div id="competition-modal" class="modal">
        <div class="modal-content">
            <span class="close-button">&times;</span>
            <h2 id="modal-title">Criar Nova Competição</h2>
            <form id="competition-form" method="POST" action="{% url 'core:competicao_criar' %}"
                data-create-url="{% url 'core:competicao_criar' %}">
                {% csrf_token %}
                <input type="hidden" id="competition-id" name="competicao_id">
                <div class="form-group">
                    <label for="competition-name">Nome da Competição</label>
                    <input type="text" id="competition-name" name="nome" required>
                </div>
                <div class="form-group">
                    <label for="competition-date">Data da Competição</label>
                    <input type="date" id="competition-date" name="data" required>
                </div>
                <div class="form-group">
                    <label for="competition-description">Descrição</label>
                    <textarea id="competition-description" name="descricao" rows="4"></textarea>
                </div>
                <hr class="form-divider">
                <h3>Detalhes da Competição</h3>
                <div class="modal-details-grid">
                    <div class="form-group">
                        <label>Modalidade</label>
                        <input type="text" id="search-modality" placeholder="Buscar modalidade..." class="search-input" style="width: 100%; padding: 8px; margin-bottom: 5px; border: 1px solid rgba(255, 255, 255, 0.1); background: rgba(255, 255, 255, 0.05); color: var(--text-color); border-radius: 4px;">
                        <div class="checkbox-group" id="competition-modality-list" style="max-height: 150px; overflow-y: auto; border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 4px; padding: 10px;">
                            <ul style="list-style: none; padding: 0;">
                                {% for mod in modalidades_disponiveis %}
                                <li style="margin-bottom: 5px;">
                                    <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                                        <input type="radio" name="modalidade_id" value="{{ mod.id }}" required> 
                                        <span>{{ mod.nome }}</span>
                                    </label>
                                </li>
                                {% empty %}
                                <li>Nenhuma modalidade cadastrada.</li>
                                {% endfor %}
                            </ul>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Equipes Participantes</label>
                        <input type="text" id="search-teams" placeholder="Buscar equipe..." class="search-input" style="width: 100%; padding: 8px; margin-bottom: 10px; border: 1px solid rgba(255, 255, 255, 0.1); background: rgba(255, 255, 255, 0.05); color: var(--text-color); border-radius: 4px;">
                        <div class="checkbox-group" id="competition-participating-teams">
                            <ul>
                                {% for equipe in equipes_disponiveis %}
                                <li>
                                    <label>
                                        <input type="checkbox" name="participantes" value="{{ equipe.id }}"> {{ equipe.nome }}
                                    </label>
                                </li>
                                {% empty %}
                                <li>Nenhuma equipe ativa cadastrada.</li>
                                {% endfor %}
                            </ul>
                        </div>
                    </div>
                </div>
                <button type="submit" class="action-button primary-button">Salvar Competição</button>
            </form>
        </div>
    </div>

    <div id="params-modal" class="modal">
        <div class="modal-content">
            <span class="close-button">&times;</span>
            <h2 id="params-modal-title">Parâmetros: <span id="current-competition-name-params"></span></h2>
            <form id="params-form" method="POST" action="">
                {% csrf_token %}
                <input type="hidden" id="params-competition-id">
                <div class="form-group">
                    <label for="param-rules-description">Descrição das Regras Específicas</label>
                    <textarea id="param-rules-description" name="regras_descricao_extra" rows="4"></textarea>
                </div>
                <div class="form-group">
                    <label for="param-scoring-type">Tipo de Pontuação (Ex: Pontos corridos, Mata-mata)</label>
                    <input type="text" id="param-scoring-type" name="tipo_pontuacao">
                </div>
                <div class="form-group">
                    <label for="param-max-teams">Número Máximo de Equipes (opcional)</label>
                    <input type="number" id="param-max-teams" name="max_equipes" min="1">
                </div>
                <button type="submit" class="action-button primary-button">Salvar Parâmetros</button>
            </form>
        </div>
    </div>

    <div id="delete-confirm-modal" class="modal">
        <div class="modal-content">
            <span class="close-button">&times;</span>
            <h2>Confirmar Exclusão</h2>
            <p>Tem certeza de que deseja excluir a competição "<strong id="competition-to-delete-name"></strong>"?</p>
            <form id="delete-form" method="POST" action="">
                {% csrf_token %}
                <div class="modal-actions">
                    <button type="button" class="action-button back-button" id="cancel-delete">Cancelar</button>
                    <button type="submit" class="action-button danger-button" id="confirm-delete">Excluir</button>
                </div>
            </form>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <script src="{% static 'js/competicoes_django.js' %}"></script>
</body>

</html>
"""

try:
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(correct_content)
    print("SUCCESS: Template overwritten with correct content (V3).")
except Exception as e:
    print(f"ERROR: Could not write file: {e}")
