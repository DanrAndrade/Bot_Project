// Arquivo: static/js/competicoes_django.js
document.addEventListener('DOMContentLoaded', function() {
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
    const modalitySelect = document.getElementById('competition-modality-select');
    const participatingTeamsDiv = document.getElementById('competition-participating-teams');

    // --- Modal de Parâmetros ---
    const paramsForm = document.getElementById('params-form');
    const paramsCompIdInput = document.getElementById('params-competition-id');
    const paramsCompNameSpan = document.getElementById('current-competition-name-params'); // Corrigido para corresponder ao HTML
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
            if(competitionIdInput) competitionIdInput.value = '';
            if(modalTitle) modalTitle.textContent = 'Criar Nova Competição';
            if (modalitySelect) modalitySelect.selectedIndex = 0;
            document.querySelectorAll('#competition-participating-teams input[type="checkbox"]').forEach(cb => cb.checked = false);
            // Garante que a action do form seja a de criar
            if (competitionForm.dataset.createUrl) {
                competitionForm.action = competitionForm.dataset.createUrl;
            } else { console.error("Atributo 'data-create-url' não encontrado no formulário."); return; }
            openModal(competitionModal);
        };
    } else { console.warn("Botão 'open-create-competition-modal' não encontrado."); }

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
                    if(competitionIdInput) competitionIdInput.value = comp.id; if(modalTitle) modalTitle.textContent = `Editar Competição: ${comp.nome}`;
                    if(competitionNameInput) competitionNameInput.value = comp.nome; if(competitionDateInput) competitionDateInput.value = comp.data;
                    if(competitionDescriptionInput) competitionDescriptionInput.value = comp.descricao || ''; if(modalitySelect) modalitySelect.value = comp.modalidade_id || '';
                    document.querySelectorAll('#competition-participating-teams input[type="checkbox"]').forEach(cb => { cb.checked = comp.equipes_ids.includes(parseInt(cb.value)); });
                    competitionForm.action = editUrl; openModal(competitionModal);
                } else { console.error('Erro ao carregar dados para edição:', result.message); } // Removido alert
            } catch (error) { console.error('Erro na requisição de detalhes:', error); alert('Erro de conexão ao buscar detalhes. Verifique o console.'); } // Mantido alert de conexão
        });
    });

    // --- Lógica MODAL DE PARÂMETROS ---
    document.querySelectorAll('.params-competition-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const button = e.currentTarget; const compId = button.dataset.id;
            if (!competitionsTable || !paramsModal) { console.error("Elementos da tabela ou modal de parâmetros não encontrados."); return; }
            const paramsDetailsUrlTemplate = competitionsTable.dataset.paramsDetailsUrlTemplate; const paramsSaveUrlTemplate = competitionsTable.dataset.paramsSaveUrlTemplate;
            if (!paramsDetailsUrlTemplate || !paramsSaveUrlTemplate) { console.error("URLs de parâmetros não encontradas na tabela."); return; }
            const detailsUrl = paramsDetailsUrlTemplate.replace('0', compId); const saveUrl = paramsSaveUrlTemplate.replace('0', compId);
            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error(`Falha ao buscar parâmetros: ${response.statusText}`);
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const params = result.parametros; if (!paramsForm) { console.error("Formulário de parâmetros não encontrado."); return; } paramsForm.reset();
                    if(paramsCompIdInput) paramsCompIdInput.value = params.id; if(paramsCompNameSpan) paramsCompNameSpan.textContent = params.nome;
                    if(paramsRulesInput) paramsRulesInput.value = params.regras_descricao_extra || ''; if(paramsScoringInput) paramsScoringInput.value = params.tipo_pontuacao || '';
                    if(paramsMaxTeamsInput) paramsMaxTeamsInput.value = params.max_equipes || ''; paramsForm.action = saveUrl; openModal(paramsModal);
                } else { console.error('Erro ao carregar parâmetros:', result.message); } // Removido alert
            } catch (error) { console.error('Erro parâmetros:', error); alert('Erro de conexão ao buscar parâmetros.'); } // Mantido alert de conexão
        });
    });

    // --- Lógica Modal de DELETAR ---
    document.querySelectorAll('.delete-competition-button').forEach(button => {
        button.addEventListener('click', e => {
            const button = e.currentTarget; const compId = button.dataset.id; const row = button.closest('tr'); if (!row) return;
            const nameCell = row.querySelector('td[data-label="Nome"]'); if (!nameCell) return; const compName = nameCell.textContent.trim();
            if (!competitionsTable) { console.error("Tabela 'competitions-table' não encontrada."); return; }
            const urlTemplate = competitionsTable.dataset.deleteUrlTemplate; if (!urlTemplate) { console.error("'data-delete-url-template' não encontrado."); return; }
            const deleteUrl = urlTemplate.replace('0', compId); if(competitionToDeleteNameSpan) competitionToDeleteNameSpan.textContent = compName;
            if(deleteForm) deleteForm.action = deleteUrl; openModal(deleteConfirmModal);
        });
    });
    if (cancelDeleteBtn) { cancelDeleteBtn.onclick = () => { closeModal(deleteConfirmModal); }; }

    // --- LÓGICA DO TOGGLE DE STATUS ---
    document.querySelectorAll('.toggle-status-input').forEach(toggle => {
        toggle.addEventListener('change', async (e) => {
            const input = e.currentTarget; const compId = input.dataset.id;
            if (!competitionsTable) { console.error("Tabela 'competitions-table' não encontrada."); return; }
            const urlTemplate = competitionsTable.dataset.toggleUrlTemplate; if (!urlTemplate) { console.error("'data-toggle-url-template' não encontrado."); return; }
            const url = urlTemplate.replace('0', compId);
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error(`Falha status: ${response.statusText}`);
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const row = input.closest('tr'); const statusBadge = row.querySelector('.status-badge');
                    if (statusBadge) { statusBadge.textContent = result.new_status_display; statusBadge.className = `status-badge status-${result.new_status}`; }
                } else { console.error('Erro toggle:', result.message); input.checked = !input.checked; } // Removido alert
            } catch (error) { console.error('Erro toggle:', error); alert('Erro de conexão ao atualizar status.'); input.checked = !input.checked; } // Mantido alert de conexão
        });
    });

    // --- Lógica Geral de Fechar Modais ---
    closeButtons.forEach(button => { button.onclick = e => { const mtc = e.target.closest('.modal'); if (mtc) closeModal(mtc); }; });
    window.onclick = event => { if (event.target && event.target.classList.contains('modal')) closeModal(event.target); };

    // --- FUNÇÃO getCookie ---
    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});