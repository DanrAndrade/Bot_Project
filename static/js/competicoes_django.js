// Arquivo: static/js/competicoes_django.js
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
            const filter = searchTeamsInput.value.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
            const listItems = document.querySelectorAll('#competition-participating-teams li');

            listItems.forEach(item => {
                const label = item.querySelector('label');
                if (label) {
                    const text = label.textContent.trim().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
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
            const filter = searchModalityInput.value.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
            const listItems = document.querySelectorAll('#competition-modality-list li');

            listItems.forEach(item => {
                const label = item.querySelector('label');
                if (label) {
                    const text = label.textContent.trim().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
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
