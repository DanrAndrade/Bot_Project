import os

# --- 1. Overwrite Template (V6) ---
template_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\botscore\templates\competicoes_v2.html'
template_content = """{% load static %}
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
                        <input type="text" id="search-modality" placeholder="Buscar modalidade..." class="search-input" style="width: 100%; padding: 8px; margin-bottom: 10px; border: 1px solid rgba(255, 255, 255, 0.1); background: rgba(255, 255, 255, 0.05); color: var(--text-color); border-radius: 4px;">
                        <div class="checkbox-group" id="competition-modality-list">
                            <ul>
                                {% for mod in modalidades_disponiveis %}
                                <li>
                                    <label>
                                        <!-- Changed type to "checkbox" for visual consistency, handled by JS mutex -->
                                        <input type="checkbox" name="modalidade_id" value="{{ mod.id }}" class="modalidade-checkbox"> {{ mod.nome }}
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

# --- 2. Overwrite JS (V6) ---
js_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\botscore\static\js\competicoes_django.js'
js_content = """// Arquivo: static/js/competicoes_django.js
document.addEventListener('DOMContentLoaded', function () {
    // --- Referências Globais ---
    const competitionModal = document.getElementById('competition-modal');
    const paramsModal = document.getElementById('params-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');
    const competitionsTable = document.getElementById('competitions-table');

    // --- Modal de Criação/Edição ---
    const openCreateCompetitionModalBtn = document.getElementById('open-create-competition-modal');
    const competitionForm = document.getElementById('competition-form');
    const competitionIdInput = document.getElementById('competition-id');
    const modalTitle = document.getElementById('modal-title');
    const competitionNameInput = document.getElementById('competition-name');
    const competitionDateInput = document.getElementById('competition-date');
    const competitionDescriptionInput = document.getElementById('competition-description');
    
    // --- Modal de Parâmetros ---
    const paramsForm = document.getElementById('params-form');
    const paramsCompIdInput = document.getElementById('params-competition-id');
    const paramsCompNameSpan = document.getElementById('current-competition-name-params');
    const paramsRulesInput = document.getElementById('param-rules-description');
    const paramsScoringInput = document.getElementById('param-scoring-type');
    const paramsMaxTeamsInput = document.getElementById('param-max-teams');

    // --- Modal de Deletar ---
    const deleteForm = document.getElementById('delete-form');
    const competitionToDeleteNameSpan = document.getElementById('competition-to-delete-name');
    const cancelDeleteBtn = document.getElementById('cancel-delete');

    // --- Funções de utilidade (GSAP para Modais) ---
    function openModal(modal) {
        if (!modal) return;
        modal.style.display = 'flex';
        const modalContent = modal.querySelector('.modal-content');
        if (modalContent) {
            gsap.fromTo(modalContent, { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' });
        }
    }

    function closeModal(modal) {
        if (!modal) return;
        const modalContent = modal.querySelector('.modal-content');
        if (modalContent) {
            gsap.to(modalContent, { opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in', onComplete: () => { modal.style.display = 'none'; } });
        }
    }

    // --- Lógica Modal de CRIAÇÃO ---
    if (openCreateCompetitionModalBtn) {
        openCreateCompetitionModalBtn.onclick = () => {
            if (!competitionForm) { console.error("Formulário de competição não encontrado!"); return; }
            competitionForm.reset();
            if (competitionIdInput) competitionIdInput.value = '';
            if (modalTitle) modalTitle.textContent = 'Criar Nova Competição';

            // Reset Modality Checkboxes
            document.querySelectorAll('input[name="modalidade_id"]').forEach(cb => cb.checked = false);

            document.querySelectorAll('#competition-participating-teams input[type="checkbox"]').forEach(cb => cb.checked = false);
            // Garante que a action do form seja a de criar
            if (competitionForm.dataset.createUrl) {
                competitionForm.action = competitionForm.dataset.createUrl;
            } else { console.error("Atributo 'data-create-url' não encontrado no formulário."); return; }
            openModal(competitionModal);

            // Reset searches
            const searchTeams = document.getElementById('search-teams');
            if (searchTeams) { searchTeams.value = ''; searchTeams.dispatchEvent(new Event('input')); }
            const searchModality = document.getElementById('search-modality');
            if (searchModality) { searchModality.value = ''; searchModality.dispatchEvent(new Event('input')); }
        };
    } else { console.warn("Botão 'open-create-competition-modal' não encontrado."); }

    // --- Lógica de Busca de Equipes ---
    const searchTeamsInput = document.getElementById('search-teams');
    if (searchTeamsInput) {
        const filterTeams = function () {
            const filter = searchTeamsInput.value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
            const listItems = document.querySelectorAll('#competition-participating-teams li');

            listItems.forEach(item => {
                const label = item.querySelector('label');
                if (label) {
                    const text = label.textContent.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
                    if (text.includes(filter)) {
                        item.style.display = '';
                    } else {
                        item.style.display = 'none';
                    }
                }
            });
        };
        searchTeamsInput.addEventListener('input', filterTeams);
        searchTeamsInput.addEventListener('keyup', filterTeams);
    }

    // --- Lógica de Busca de Modalidade e Seleção Única (Mutex) ---
    const searchModalityInput = document.getElementById('search-modality');
    const modalityCheckboxes = document.querySelectorAll('input[name="modalidade_id"]');

    // Enforce Single Selection (Mutex) for Modality Checkboxes
    modalityCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            if (this.checked) {
                modalityCheckboxes.forEach(cb => {
                    if (cb !== this) cb.checked = false;
                });
            }
        });
    });

    if (searchModalityInput) {
        const filterModality = function () {
            const filter = searchModalityInput.value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
            const listItems = document.querySelectorAll('#competition-modality-list li');

            listItems.forEach(item => {
                const label = item.querySelector('label');
                if (label) {
                    const text = label.textContent.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
                    if (text.includes(filter)) {
                        item.style.display = '';
                    } else {
                        item.style.display = 'none';
                    }
                }
            });
        };
        searchModalityInput.addEventListener('input', filterModality);
        searchModalityInput.addEventListener('keyup', filterModality);
    }

    // --- Lógica MODAL DE EDIÇÃO ---
    document.querySelectorAll('.edit-competition-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const button = e.currentTarget; const compId = button.dataset.id;
            if (!competitionsTable) { console.error("Tabela 'competitions-table' não encontrada."); return; }
            const detailsUrlTemplate = competitionsTable.dataset.detailsUrlTemplate;
            const editUrlTemplate = competitionsTable.dataset.editUrlTemplate;
            if (!detailsUrlTemplate || !editUrlTemplate) { console.error("URLs de detalhes ou edição não encontradas na tabela."); return; }
            const detailsUrl = detailsUrlTemplate.replace('0', compId); const editUrl = editUrlTemplate.replace('0', compId);
            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error(`Falha ao buscar detalhes: ${response.statusText}`);
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const comp = result.competicao; if (!competitionForm) return; competitionForm.reset();

                    // Reset searches
                    const searchTeams = document.getElementById('search-teams');
                    if (searchTeams) { searchTeams.value = ''; searchTeams.dispatchEvent(new Event('input')); }
                    const searchModality = document.getElementById('search-modality');
                    if (searchModality) { searchModality.value = ''; searchModality.dispatchEvent(new Event('input')); }

                    if (competitionIdInput) competitionIdInput.value = comp.id;
                    if (competitionNameInput) competitionNameInput.value = comp.nome;
                    if (competitionDateInput) competitionDateInput.value = comp.data;
                    if (competitionDescriptionInput) competitionDescriptionInput.value = comp.descricao;
                    if (modalTitle) modalTitle.textContent = `Editar Competição: ${comp.nome}`;
                    if (competitionForm.dataset.createUrl) competitionForm.action = editUrl;

                    // Set Modality Checkbox
                    if (comp.modalidade_id) {
                        const modCheckbox = document.querySelector(`input[name="modalidade_id"][value="${comp.modalidade_id}"]`);
                        if (modCheckbox) modCheckbox.checked = true;
                    }
                    
                    // Set Participating Teams
                    const teams = comp.equipes_participantes || [];
                    teams.forEach(teamId => {
                        const cb = document.querySelector(`#competition-participating-teams input[value="${teamId}"]`);
                        if (cb) cb.checked = true;
                    });
                    openModal(competitionModal);
                } else { alert("Erro ao carregar detalhes: " + result.mensagem); }
            } catch (error) { console.error(error); alert("Erro de conexão ao buscar detalhes."); }
        });
    });

    // --- Outros Modais (Parâmetros, Delete, Toggle Status) ---
    // (Mantido igual à lógica existente, simplificado aqui no Master Script)
    
    // Params Modal
    document.querySelectorAll('.params-competition-button').forEach(btn => {
        btn.addEventListener('click', async (e) => {
             const compId = e.currentTarget.dataset.id;
             const url = competitionsTable.dataset.paramsDetailsUrlTemplate.replace('0', compId);
             try {
                const res = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') }});
                if(!res.ok) throw new Error("Erro fetch params");
                const data = await res.json();
                if(data.status==='sucesso') {
                    paramsCompIdInput.value = compId;
                    paramsCompNameSpan.textContent = data.competicao.nome;
                    
                    // Parse JSON params if needed, or just fill fields
                    if(data.parametros) {
                        paramsRulesInput.value = data.parametros.regras_descricao_extra || '';
                        paramsScoringInput.value = data.parametros.tipo_pontuacao || '';
                        paramsMaxTeamsInput.value = data.parametros.max_equipes || '';
                    } else {
                        paramsForm.reset(); paramsCompIdInput.value = compId; paramsCompNameSpan.textContent = data.competicao.nome;
                    }

                    paramsForm.action = competitionsTable.dataset.paramsSaveUrlTemplate.replace('0', compId);
                    openModal(paramsModal);
                }
             } catch(err) { console.error(err); alert('Erro ao abrir parâmetros'); }
        });
    });

    // Delete Modal
    document.querySelectorAll('.delete-competition-button').forEach(btn => {
        btn.onclick = (e) => {
            const compId = e.currentTarget.dataset.id;
            const row = e.currentTarget.closest('tr');
            const compName = row.querySelector('[data-label="Nome"]').textContent;
            competitionToDeleteNameSpan.textContent = compName;
            deleteForm.action = competitionsTable.dataset.deleteUrlTemplate.replace('0', compId);
            openModal(deleteConfirmModal);
        }
    });

    closeButtons.forEach(btn => {
        btn.onclick = (e) => { closeModal(e.target.closest('.modal')); }
    });
    window.onclick = (e) => {
        if (e.target.classList.contains('modal')) closeModal(e.target);
    }
    if(cancelDeleteBtn) cancelDeleteBtn.onclick = () => closeModal(deleteConfirmModal);

    // Toggle Status
    document.querySelectorAll('.toggle-status-input').forEach(input => {
        input.addEventListener('change', async function() {
              const compId = this.dataset.id;
              const newStatus = this.checked ? 'active' : 'inactive';
              const label = this.closest('label'); // se precisar
              const url = competitionsTable.dataset.toggleUrlTemplate.replace('0', compId);
              try {
                  const formData = new FormData(); formData.append('status', newStatus);
                  const res = await fetch(url, { method:'POST', body: formData, headers: {'X-CSRFToken': getCookie('csrftoken')} });
                  if(!res.ok) throw new Error();
                  const data = await res.json();
                  if(data.status === 'sucesso') {
                      // Update badge
                      const row = document.querySelector(`tr[data-id="${compId}"]`);
                      const badge = row.querySelector('.status-badge');
                      badge.className = `status-badge status-${data.novo_status}`;
                      badge.textContent = data.novo_status === 'active' ? 'Ativa' : 'Inativa';
                  } else {
                      this.checked = !this.checked; alert('Erro ao atualizar status');
                  }
              } catch(err) {
                  console.error(err); this.checked = !this.checked; alert('Erro de conexão');
              }
        });
    });

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});
"""

# Helper to write
def write_safe(path, content, desc):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"SUCCESS: {desc}")
    except Exception as e:
        print(f"ERROR {desc}: {e}")

write_safe(template_path, template_content, "Competicoes V2 Template")
write_safe(js_path, js_content, "Competicoes Django JS")
