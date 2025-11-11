// Arquivo: static/js/equipes_django.js
document.addEventListener('DOMContentLoaded', function() {
    // --- Referências Globais ---
    const teamsTable = document.getElementById('teams-table');
    const equipeModal = document.getElementById('equipe-modal');
    const membersModal = document.getElementById('members-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const assocModalidadeModal = document.getElementById('assoc-modalidade-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');

    // --- Modal de Criação/Edição Equipe ---
    const openCreateEquipeModalBtn = document.getElementById('open-create-equipe-modal');
    const equipeForm = document.getElementById('equipe-form');
    const equipeIdInput = document.getElementById('equipe-id');
    const equipeModalTitle = document.getElementById('equipe-modal-title');
    const equipeNameInput = document.getElementById('equipe-name');
    const equipeLeaderInput = document.getElementById('equipe-leader');
    const equipeDescriptionInput = document.getElementById('equipe-description');
    const equipeStatusSelect = document.getElementById('equipe-status');

    // --- Modal de Integrantes ---
    const membersForm = document.getElementById('members-form');
    const membersEquipeIdInput = document.getElementById('members-equipe-id');
    const currentEquipeMembersNameSpan = document.getElementById('current-equipe-members-name');
    const membersListDiv = document.getElementById('members-list');
    const addMemberButton = document.getElementById('add-member-button');

    // --- Modal de Deletar Equipe ---
    const deleteEquipeForm = document.getElementById('delete-equipe-form');
    const equipeToDeleteNameSpan = document.getElementById('equipe-to-delete-name');
    const cancelDeleteEquipeBtn = document.getElementById('cancel-delete-equipe');

    // --- Modal Associar Modalidade ---
    const assocModalidadeForm = document.getElementById('assoc-modalidade-form');
    const assocModalidadeEquipeIdInput = document.getElementById('assoc-modalidade-equipe-id');
    const currentEquipeAssocNameSpan = document.getElementById('current-equipe-assoc-name');
    const availableModalitiesCheckboxesDiv = document.getElementById('available-modalities-checkboxes');


    // --- Funções de utilidade (GSAP para Modais) ---
    function openModal(modal) { if (!modal) return; modal.style.display = 'flex'; const mc = modal.querySelector('.modal-content'); if (mc) gsap.fromTo(mc, { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' }); }
    function closeModal(modal) { if (!modal) return; const mc = modal.querySelector('.modal-content'); if (mc) gsap.to(mc, { opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in', onComplete: () => { modal.style.display = 'none'; } }); }

    // --- Lógica Modal de CRIAÇÃO Equipe ---
    if (openCreateEquipeModalBtn) {
        openCreateEquipeModalBtn.onclick = () => {
            if (!equipeForm) return; equipeForm.reset();
            if(equipeIdInput) equipeIdInput.value = '';
            if(equipeModalTitle) equipeModalTitle.textContent = 'Cadastrar Nova Equipe';
            if(equipeStatusSelect) equipeStatusSelect.value = 'active';
            if (equipeForm.dataset.createUrl) { equipeForm.action = equipeForm.dataset.createUrl; } else { console.error("data-create-url não encontrado."); return; }
            openModal(equipeModal);
        };
    }

    // --- Lógica MODAL DE EDIÇÃO Equipe ---
    document.querySelectorAll('.edit-equipe-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const equipeId = e.currentTarget.dataset.id; if (!teamsTable) return;
            const detailsUrlTemplate = teamsTable.dataset.detailsUrlTemplate; const editUrlTemplate = teamsTable.dataset.editUrlTemplate;
            if (!detailsUrlTemplate || !editUrlTemplate) { console.error("URLs detalhes/editar não encontradas."); return; }
            const detailsUrl = detailsUrlTemplate.replace('0', equipeId); const editUrl = editUrlTemplate.replace('0', equipeId);
            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error('Falha ao buscar detalhes.');
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const eq = result.equipe; if (!equipeForm) return; equipeForm.reset();
                    if(equipeIdInput) equipeIdInput.value = eq.id; if(equipeModalTitle) equipeModalTitle.textContent = `Editar Equipe: ${eq.nome}`;
                    if(equipeNameInput) equipeNameInput.value = eq.nome; if(equipeLeaderInput) equipeLeaderInput.value = eq.lider || '';
                    if(equipeDescriptionInput) equipeDescriptionInput.value = eq.descricao || ''; if(equipeStatusSelect) equipeStatusSelect.value = eq.status || 'active';
                    equipeForm.action = editUrl; openModal(equipeModal);
                } else { console.error('Erro:', result.message); } // Removido alert
            } catch (error) { console.error('Erro editar equipe:', error); alert('Erro de conexão.'); } // Mantido alert de conexão
        });
    });

    // --- Lógica MODAL DE INTEGRANTES ---
    function renderMembersList(membersData = []) { if (!membersListDiv) return; membersListDiv.innerHTML = ''; if (membersData.length === 0) membersListDiv.innerHTML = '<p style="text-align: center; color: #888;">Nenhum integrante.</p>'; membersData.forEach(member => addMemberItem(member.nome, member.matricula_id, member.id)); }
    function addMemberItem(name = '', matricula = '', db_id = null) { if (!membersListDiv) return; const item = document.createElement('div'); item.classList.add('member-item'); item.dataset.dbId = db_id || ''; item.innerHTML = `<input type="text" class="member-name" placeholder="Nome" value="${name}" required><input type="text" class="member-id" placeholder="Matrícula/ID" value="${matricula || ''}"><button type="button" class="remove-member-button" title="Remover"><i class="fas fa-times"></i></button>`; membersListDiv.appendChild(item); item.querySelector('.remove-member-button').onclick = () => item.remove(); }
    if (addMemberButton) { addMemberButton.onclick = () => addMemberItem(); }
    document.querySelectorAll('.members-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const equipeId = e.currentTarget.dataset.id; if (!teamsTable) return;
            const urlTemplate = teamsTable.dataset.membersDetailsUrlTemplate; if (!urlTemplate) return; const url = urlTemplate.replace('0', equipeId);
            try {
                const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } }); if (!response.ok) throw new Error('Falha busca integrantes.');
                const result = await response.json(); if (result.status === 'sucesso') { if(membersEquipeIdInput) membersEquipeIdInput.value = result.id; if(currentEquipeMembersNameSpan) currentEquipeMembersNameSpan.textContent = result.nome; renderMembersList(result.integrantes); openModal(membersModal); } else { console.error('Erro:', result.message); } // Removido alert
            } catch (error) { console.error('Erro integrantes:', error); alert('Erro de conexão.'); } // Mantido alert de conexão
        });
    });
    if (membersForm) {
        membersForm.onsubmit = async (e) => {
            e.preventDefault(); const equipeId = membersEquipeIdInput.value; if (!teamsTable) return; const urlTemplate = teamsTable.dataset.membersSaveUrlTemplate; if (!urlTemplate) return; const url = urlTemplate.replace('0', equipeId);
            const data = []; membersListDiv.querySelectorAll('.member-item').forEach(item => { const name = item.querySelector('.member-name').value.trim(); const matricula = item.querySelector('.member-id').value.trim(); const db_id = item.dataset.dbId ? parseInt(item.dataset.dbId) : null; if (name) data.push({ nome: name, id: matricula, db_id: db_id }); });
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ integrantes: data }) }); if (!response.ok) throw new Error('Falha salvar integrantes.');
                const result = await response.json(); if (result.status === 'sucesso') { closeModal(membersModal); location.reload(); } else { console.error('Erro salvar integrantes:', result.message); } // Removido alert
            } catch (error) { console.error('Erro salvar integrantes:', error); alert('Erro de conexão ao salvar.'); } // Mantido alert de conexão
        };
    }

    // --- Lógica MODAL ASSOCIAR MODALIDADES ---
    document.querySelectorAll('.assoc-modalidade-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const equipeId = e.currentTarget.dataset.id; if (!teamsTable || !assocModalidadeModal) return;
            const urlTemplate = teamsTable.dataset.assocModDetailsUrlTemplate; if (!urlTemplate) { console.error("URL detalhes assoc mod não encontrada."); return; }
            const url = urlTemplate.replace('0', equipeId); if(availableModalitiesCheckboxesDiv) availableModalitiesCheckboxesDiv.innerHTML = '<p>Carregando...</p>'; openModal(assocModalidadeModal);
            try {
                const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } }); if (!response.ok) throw new Error('Falha ao buscar associações.');
                const result = await response.json(); if (result.status === 'sucesso') { if(assocModalidadeEquipeIdInput) assocModalidadeEquipeIdInput.value = result.equipe_id; if(currentEquipeAssocNameSpan) currentEquipeAssocNameSpan.textContent = result.equipe_nome; if(availableModalitiesCheckboxesDiv) { availableModalitiesCheckboxesDiv.innerHTML = ''; const ul = document.createElement('ul'); if (result.all_active_mods.length > 0) { result.all_active_mods.forEach(mod => { const isChecked = result.associated_mod_ids.includes(mod.id); const li = document.createElement('li'); li.innerHTML = `<label><input type="checkbox" name="modalidades_assoc" value="${mod.id}" ${isChecked ? 'checked' : ''}> ${mod.nome}</label>`; ul.appendChild(li); }); } else { ul.innerHTML = '<li>Nenhuma modalidade ativa encontrada.</li>'; } availableModalitiesCheckboxesDiv.appendChild(ul); } } else { console.error('Erro:', result.message); closeModal(assocModalidadeModal); } // Removido alert
            } catch (error) { console.error('Erro assoc mod:', error); alert('Erro de conexão.'); closeModal(assocModalidadeModal); } // Mantido alert de conexão
        });
    });
    if (assocModalidadeForm) {
        assocModalidadeForm.onsubmit = async (e) => {
            e.preventDefault(); const equipeId = assocModalidadeEquipeIdInput.value; if (!teamsTable) return;
            const urlTemplate = teamsTable.dataset.assocModSaveUrlTemplate; if (!urlTemplate) { console.error("URL salvar assoc mod não encontrada."); return; }
            const url = urlTemplate.replace('0', equipeId); const ids = []; availableModalitiesCheckboxesDiv.querySelectorAll('input[type="checkbox"]:checked').forEach(cb => { ids.push(cb.value); });
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ modalidade_ids: ids }) });
                if (!response.ok) throw new Error(`Falha ao salvar: ${response.statusText}`);
                const result = await response.json(); if (result.status === 'sucesso') { closeModal(assocModalidadeModal); } else { console.error('Erro salvar assoc:', result.message); } // Removido alert
            } catch (error) { console.error('Erro salvar assoc mod:', error); alert('Erro de conexão ao salvar.'); } // Mantido alert de conexão
        };
    }

    // --- Lógica Modal de DELETAR Equipe ---
    document.querySelectorAll('.delete-equipe-button').forEach(button => {
        button.addEventListener('click', e => {
            const equipeId = e.currentTarget.dataset.id; const row = button.closest('tr'); if (!row) return;
            const nameCell = row.querySelector('td[data-label="Nome da Equipe"]'); if (!nameCell) return;
            const equipeName = nameCell.textContent.trim(); if (!teamsTable) return;
            const urlTemplate = teamsTable.dataset.deleteUrlTemplate; if (!urlTemplate) return;
            const deleteUrl = urlTemplate.replace('0', equipeId); if(equipeToDeleteNameSpan) equipeToDeleteNameSpan.textContent = equipeName;
            if(deleteEquipeForm) deleteEquipeForm.action = deleteUrl; openModal(deleteConfirmModal);
        });
    });
    if (cancelDeleteEquipeBtn) { cancelDeleteEquipeBtn.onclick = () => { closeModal(deleteConfirmModal); }; }

    // --- Lógica Geral de Fechar Modais ---
    closeButtons.forEach(button => { button.onclick = e => { const mtc = e.target.closest('.modal'); if (mtc) closeModal(mtc); }; });
    window.onclick = event => { if (event.target && event.target.classList.contains('modal')) closeModal(event.target); };

    // --- FUNÇÃO getCookie ---
    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});