// Arquivo: static/js/modalidades_django.js

document.addEventListener('DOMContentLoaded', function() {

    // --- Referências Globais ---
    const modalitiesTable = document.getElementById('modalities-table');
    const modalidadeModal = document.getElementById('modalidade-modal');
    const rulesModal = document.getElementById('rules-modal');
    const criteriaModal = document.getElementById('criteria-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');

    // --- Modal de Criação/Edição ---
    const openCreateModalidadeModalBtn = document.getElementById('open-create-modalidade-modal');
    const modalidadeForm = document.getElementById('modalidade-form');
    const modalidadeIdInput = document.getElementById('modalidade-id');
    const modalidadeModalTitle = document.getElementById('modalidade-modal-title');
    const modalidadeNameInput = document.getElementById('modalidade-name');
    const modalidadeDescriptionInput = document.getElementById('modalidade-description');
    const modalidadeRoundsInput = document.getElementById('modalidade-rounds');
    const modalidadeStatusSelect = document.getElementById('modalidade-status');

    // --- Modal de Regras ---
    const rulesForm = document.getElementById('rules-form');
    const rulesModalidadeIdInput = document.getElementById('rules-modalidade-id');
    const currentModalidadeRulesNameSpan = document.getElementById('current-modalidade-rules-name');
    const rulesDescriptionInput = document.getElementById('rules-description');

    // --- Modal de Critérios ---
    const criteriaForm = document.getElementById('criteria-form');
    const criteriaModalidadeIdInput = document.getElementById('criteria-modalidade-id');
    const currentModalidadeCriteriaNameSpan = document.getElementById('current-modalidade-criteria-name');
    const criteriaListDiv = document.getElementById('criteria-list');
    const addCriterionButton = document.getElementById('add-criterion-button');

    // --- Modal de Deletar ---
    const deleteModForm = document.getElementById('delete-mod-form');
    const modalidadeToDeleteNameSpan = document.getElementById('modalidade-to-delete-name');
    const cancelDeleteModBtn = document.getElementById('cancel-delete-mod');


    // --- Funções de utilidade (GSAP para Modais) ---
    function openModal(modal) {
        if (!modal) return;
        modal.style.display = 'flex';
        const mc = modal.querySelector('.modal-content');
        if (mc) gsap.fromTo(mc, { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' });
    }
    function closeModal(modal) {
        if (!modal) return;
        const mc = modal.querySelector('.modal-content');
        if (mc) gsap.to(mc, { opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in', onComplete: () => { modal.style.display = 'none'; } });
    }

    // --- Lógica Modal de CRIAÇÃO ---
    if (openCreateModalidadeModalBtn) {
        openCreateModalidadeModalBtn.onclick = () => {
            if (!modalidadeForm) return;
            modalidadeForm.reset();
            if (modalidadeIdInput) modalidadeIdInput.value = '';
            if (modalidadeModalTitle) modalidadeModalTitle.textContent = 'Criar Nova Modalidade';
            if (modalidadeRoundsInput) modalidadeRoundsInput.value = 1;
            if (modalidadeStatusSelect) modalidadeStatusSelect.value = 'active';
            if (modalidadeForm.dataset.createUrl) {
                modalidadeForm.action = modalidadeForm.dataset.createUrl;
            } else {
                console.error("data-create-url não encontrado no form.");
                return;
            }
            openModal(modalidadeModal);
        };
    }

    // --- Lógica MODAL DE EDIÇÃO (Detalhes Básicos) ---
    document.querySelectorAll('.edit-modalidade-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const modId = e.currentTarget.dataset.id;
            if (!modalitiesTable) return;
            const detailsUrlTemplate = modalitiesTable.dataset.detailsUrlTemplate;
            const editUrlTemplate = modalitiesTable.dataset.editUrlTemplate;
            if (!detailsUrlTemplate || !editUrlTemplate) { console.error("URLs detalhes/editar não encontradas."); return; }
            const detailsUrl = detailsUrlTemplate.replace('0', modId);
            const editUrl = editUrlTemplate.replace('0', modId);

            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error('Falha ao buscar detalhes.');
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const mod = result.modalidade;
                    if (!modalidadeForm) return;
                    modalidadeForm.reset();
                    if (modalidadeIdInput) modalidadeIdInput.value = mod.id;
                    if (modalidadeModalTitle) modalidadeModalTitle.textContent = `Editar Modalidade: ${mod.nome}`;
                    if (modalidadeNameInput) modalidadeNameInput.value = mod.nome;
                    if (modalidadeDescriptionInput) modalidadeDescriptionInput.value = mod.descricao || '';
                    if (modalidadeRoundsInput) modalidadeRoundsInput.value = mod.num_rodadas || 1;
                    if (modalidadeStatusSelect) modalidadeStatusSelect.value = mod.status || 'active';
                    modalidadeForm.action = editUrl; // Aponta form para URL de edição
                    openModal(modalidadeModal);
                } else {
                    console.error('Erro ao carregar dados:', result.message);
                }
            } catch (error) {
                console.error('Erro editar:', error);
                alert('Erro de conexão ao buscar detalhes.'); // Mantém alerta de conexão
            }
        });
    });

    // --- Lógica MODAL DE REGRAS ---
    document.querySelectorAll('.rules-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const modId = e.currentTarget.dataset.id;
            if (!modalitiesTable) return;
            const rulesDetailsUrlTemplate = modalitiesTable.dataset.rulesDetailsUrlTemplate;
            const rulesSaveUrlTemplate = modalitiesTable.dataset.rulesSaveUrlTemplate;
            if (!rulesDetailsUrlTemplate || !rulesSaveUrlTemplate) { console.error("URLs regras não encontradas."); return; }
            const detailsUrl = rulesDetailsUrlTemplate.replace('0', modId);
            const saveUrl = rulesSaveUrlTemplate.replace('0', modId);

            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error('Falha ao buscar regras.');
                const result = await response.json();
                if (result.status === 'sucesso') {
                    if (!rulesForm) return;
                    rulesForm.reset();
                    if (rulesModalidadeIdInput) rulesModalidadeIdInput.value = result.id;
                    if (currentModalidadeRulesNameSpan) currentModalidadeRulesNameSpan.textContent = result.nome;
                    if (rulesDescriptionInput) rulesDescriptionInput.value = result.regras || '';
                    rulesForm.action = saveUrl; // Aponta form para URL de salvar regras
                    openModal(rulesModal);
                } else {
                    console.error('Erro ao carregar regras:', result.message);
                }
            } catch (error) {
                console.error('Erro regras:', error);
                alert('Erro de conexão ao buscar regras.'); // Mantém alerta de conexão
            }
        });
    });

    // --- Lógica MODAL DE CRITÉRIOS ---
    function renderCriteriaList(criteriaData = []) {
        if (!criteriaListDiv) return;
        criteriaListDiv.innerHTML = ''; // Limpa a lista
        if (criteriaData.length === 0) {
            criteriaListDiv.innerHTML = '<p style="text-align: center; color: #888;">Nenhum critério definido.</p>';
        }
        criteriaData.forEach(criterion => addCriterionItem(criterion.nome));
    }

    function addCriterionItem(name = '') {
        if (!criteriaListDiv) return;
        const criterionItem = document.createElement('div');
        criterionItem.classList.add('criterion-item');
        criterionItem.innerHTML = `<input type="text" class="criterion-name" placeholder="Nome do Critério" value="${name}" required><button type="button" class="remove-criterion-button"><i class="fas fa-times"></i></button>`;
        criteriaListDiv.appendChild(criterionItem);
        criterionItem.querySelector('.remove-criterion-button').onclick = () => criterionItem.remove();
    }

    if (addCriterionButton) {
        addCriterionButton.onclick = () => addCriterionItem();
    }

    document.querySelectorAll('.criteria-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const modId = e.currentTarget.dataset.id;
            if (!modalitiesTable) return;
            const urlTemplate = modalitiesTable.dataset.criteriaDetailsUrlTemplate;
            if (!urlTemplate) { console.error("URL detalhes critérios não encontrada."); return; }
            const url = urlTemplate.replace('0', modId);
            try {
                const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error('Falha ao buscar critérios.');
                const result = await response.json();
                if (result.status === 'sucesso') {
                    if (criteriaModalidadeIdInput) criteriaModalidadeIdInput.value = result.id;
                    if (currentModalidadeCriteriaNameSpan) currentModalidadeCriteriaNameSpan.textContent = result.nome;
                    renderCriteriaList(result.criterios); // Popula a lista
                    openModal(criteriaModal);
                } else {
                    console.error('Erro ao carregar critérios:', result.message);
                }
            } catch (error) {
                console.error('Erro critérios:', error);
                alert('Erro de conexão ao buscar critérios.'); // Mantém alerta de conexão
            }
        });
    });

    // Salvar Critérios (via Fetch POST com JSON)
    if (criteriaForm) {
        criteriaForm.onsubmit = async (e) => {
            e.preventDefault();
            const modId = criteriaModalidadeIdInput.value;
            if (!modalitiesTable) return;
            const urlTemplate = modalitiesTable.dataset.criteriaSaveUrlTemplate;
            if (!urlTemplate) { console.error("URL salvar critérios não encontrada."); return; }
            const url = urlTemplate.replace('0', modId);
            const names = [];
            criteriaListDiv.querySelectorAll('.criterion-item .criterion-name').forEach(input => {
                const name = input.value.trim();
                if (name) names.push(name);
            });
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ criterios: names }) });
                if (!response.ok) throw new Error(`Falha ao salvar: ${response.statusText}`);
                const result = await response.json();
                if (result.status === 'sucesso') {
                    closeModal(criteriaModal);
                    // Não precisa de alert, a view retorna JSON
                } else {
                    console.error('Erro salvar critérios:', result.message);
                }
            } catch (error) {
                console.error('Erro salvar critérios:', error);
                alert('Erro de conexão ao salvar.'); // Mantém alerta de conexão
            }
        };
    }

    // --- Lógica Modal de DELETAR ---
    document.querySelectorAll('.delete-modalidade-button').forEach(button => {
        button.addEventListener('click', e => {
            const modId = e.currentTarget.dataset.id;
            const row = button.closest('tr'); if (!row) return;
            const nameCell = row.querySelector('td[data-label="Nome"]'); if (!nameCell) return;
            const modName = nameCell.textContent.trim();
            if (!modalitiesTable) return;
            const urlTemplate = modalitiesTable.dataset.deleteUrlTemplate; if (!urlTemplate) return;
            const deleteUrl = urlTemplate.replace('0', modId);
            if (modalidadeToDeleteNameSpan) modalidadeToDeleteNameSpan.textContent = modName;
            if (deleteModForm) deleteModForm.action = deleteUrl;
            openModal(deleteConfirmModal);
        });
    });
    if (cancelDeleteModBtn) { cancelDeleteModBtn.onclick = () => { closeModal(deleteConfirmModal); }; }

    // --- Lógica Geral de Fechar Modais ---
    closeButtons.forEach(button => { button.onclick = e => { const mtc = e.target.closest('.modal'); if (mtc) closeModal(mtc); }; });
    window.onclick = event => { if (event.target && event.target.classList.contains('modal')) closeModal(event.target); };

    // --- FUNÇÃO getCookie ---
    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});