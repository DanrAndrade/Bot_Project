document.addEventListener('DOMContentLoaded', function() {
    // Referências aos elementos do DOM
    const teamsTableBody = document.getElementById('teams-table-body');
    const equipeModal = document.getElementById('equipe-modal');
    const membersModal = document.getElementById('members-modal');
    const assocModalidadeModal = document.getElementById('assoc-modalidade-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const openCreateEquipeModalBtn = document.getElementById('open-create-equipe-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');
    const equipeForm = document.getElementById('equipe-form');
    const membersForm = document.getElementById('members-form');
    const assocModalidadeForm = document.getElementById('assoc-modalidade-form');
    const equipeIdInput = document.getElementById('equipe-id');
    const equipeModalTitle = document.getElementById('equipe-modal-title');
    const equipeNameInput = document.getElementById('equipe-name');
    const equipeLeaderInput = document.getElementById('equipe-leader');
    const equipeDescriptionInput = document.getElementById('equipe-description');
    const equipeStatusSelect = document.getElementById('equipe-status');
    const currentEquipeMembersNameSpan = document.getElementById('current-equipe-members-name');
    const membersEquipeIdInput = document.getElementById('members-equipe-id');
    const membersListDiv = document.getElementById('members-list');
    const addMemberButton = document.getElementById('add-member-button');
    const currentEquipeAssocNameSpan = document.getElementById('current-equipe-assoc-name');
    const assocModalidadeEquipeIdInput = document.getElementById('assoc-modalidade-equipe-id');
    const availableModalitiesCheckboxesDiv = document.getElementById('available-modalities-checkboxes');
    const equipeToDeleteNameSpan = document.getElementById('equipe-to-delete-name');
    const confirmDeleteBtn = document.getElementById('confirm-delete');
    const cancelDeleteBtn = document.getElementById('cancel-delete');

    let teams = [];
    let currentEquipeIdToDelete = null;

    const allModalities = JSON.parse(localStorage.getItem('modalities')) || [{ id: '1', name: 'Sumô Robótico' }, { id: '2', name: 'Seguidor de Linha' }, { id: '3', name: 'Robô Resgate' }];

    function openModal(modal) {
        if(modal) {
            modal.style.display = 'flex';
            gsap.fromTo(modal.querySelector('.modal-content'), { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' });
        }
    }
    function closeModal(modal) {
        if(modal) {
            gsap.to(modal.querySelector('.modal-content'), { 
                opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in',
                onComplete: () => { modal.style.display = 'none'; }
            });
        }
    }

    function loadTeams() {
        teams = JSON.parse(localStorage.getItem('teams')) || [
            { id: '1', name: 'Equipe Alpha', leader: 'Prof. Carlos Silva', description: 'Somos os melhores no sumô!', status: 'active', members: [{ name: 'João Silva', id: '12345' }, { name: 'Maria Souza', id: '67890' }], associatedModalities: ['Sumô Robótico'] },
            { id: '2', name: 'Tech Titans', leader: 'Dra. Ana Costa', description: 'Inovação e velocidade em linha.', status: 'active', members: [{ name: 'Pedro Alves', id: '54321' }], associatedModalities: ['Seguidor de Linha', 'Robô Resgate'] }
        ];
        renderTeamsTable();
    }

    function renderTeamsTable() {
        if(!teamsTableBody) return;
        teamsTableBody.innerHTML = '';
        teams.forEach(team => {
            const row = teamsTableBody.insertRow();
            
            const cellName = row.insertCell();
            cellName.textContent = team.name;
            cellName.dataset.label = "Nome da Equipe";

            const cellLeader = row.insertCell();
            cellLeader.textContent = team.leader || 'N/A';
            cellLeader.dataset.label = "Líder";
            
            const cellMembers = row.insertCell();
            cellMembers.textContent = team.members ? team.members.length : 0;
            cellMembers.dataset.label = "Nº Integrantes";

            const cellStatus = row.insertCell();
            cellStatus.innerHTML = `<span class="status-badge status-${team.status}">${team.status === 'active' ? 'Ativa' : 'Inativa'}</span>`;
            cellStatus.dataset.label = "Status";
            
            const actionsCell = row.insertCell();
            actionsCell.classList.add('action-buttons-cell');
            actionsCell.dataset.label = "Ações";
            actionsCell.innerHTML = `
                <button class="action-icon-button edit-equipe-button" data-id="${team.id}" title="Editar Equipe"><i class="fas fa-edit"></i></button>
                <button class="action-icon-button members-button" data-id="${team.id}" title="Registrar Integrantes"><i class="fas fa-users"></i></button>
                <button class="action-icon-button assoc-modalidade-button" data-id="${team.id}" title="Associar à Modalidade"><i class="fas fa-link"></i></button>
                <button class="action-icon-button delete-equipe-button" data-id="${team.id}" title="Excluir Equipe"><i class="fas fa-trash-alt"></i></button>
            `;
        });
        addTableEventListeners();
    }

    function addTableEventListeners() {
        document.querySelectorAll('.edit-equipe-button').forEach(b => b.onclick = (e) => openEditEquipeModal(e.currentTarget.dataset.id));
        document.querySelectorAll('.members-button').forEach(b => b.onclick = (e) => openMembersModal(e.currentTarget.dataset.id));
        document.querySelectorAll('.assoc-modalidade-button').forEach(b => b.onclick = (e) => openAssocModalidadeModal(e.currentTarget.dataset.id));
        document.querySelectorAll('.delete-equipe-button').forEach(b => b.onclick = (e) => openDeleteConfirmModal(e.currentTarget.dataset.id));
    }

    if(openCreateEquipeModalBtn) openCreateEquipeModalBtn.onclick = () => {
        equipeForm.reset();
        equipeIdInput.value = '';
        equipeModalTitle.textContent = 'Cadastrar Nova Equipe';
        equipeStatusSelect.value = 'active';
        openModal(equipeModal);
    };

    function openEditEquipeModal(id) {
        const equipe = teams.find(t => t.id === id);
        if (equipe) {
            equipeIdInput.value = equipe.id;
            equipeNameInput.value = equipe.name;
            equipeLeaderInput.value = equipe.leader || '';
            equipeDescriptionInput.value = equipe.description || '';
            equipeStatusSelect.value = equipe.status;
            equipeModalTitle.textContent = `Editar Equipe: ${equipe.name}`;
            openModal(equipeModal);
        }
    }

    if(equipeForm) equipeForm.onsubmit = (e) => {
        e.preventDefault();
        const id = equipeIdInput.value;
        const name = equipeNameInput.value;
        const leader = equipeLeaderInput.value;
        const description = equipeDescriptionInput.value;
        const status = equipeStatusSelect.value;

        if (id) {
            const index = teams.findIndex(t => t.id === id);
            if (index !== -1) {
                teams[index] = {...teams[index], name, leader, description, status };
            }
        } else {
            const newId = (teams.length > 0 ? Math.max(...teams.map(t => parseInt(t.id))) + 1 : 1).toString();
            teams.push({ id: newId, name, leader, description, status, members: [], associatedModalities: [] });
        }
        localStorage.setItem('teams', JSON.stringify(teams));
        renderTeamsTable();
        closeModal(equipeModal);
    };

    function renderMembersList(members) {
        membersListDiv.innerHTML = '';
        (members || []).forEach(member => addMemberItem(member.name, member.id));
    }

    function addMemberItem(name = '', id = '') {
        const memberItem = document.createElement('div');
        memberItem.classList.add('member-item');
        memberItem.innerHTML = `<input type="text" class="member-name" placeholder="Nome do Integrante" value="${name}"><input type="text" class="member-id" placeholder="Matrícula / ID" value="${id}"><button type="button" class="remove-member-button"><i class="fas fa-times"></i></button>`;
        membersListDiv.appendChild(memberItem);
        memberItem.querySelector('.remove-member-button').onclick = () => memberItem.remove();
    }

    if(addMemberButton) addMemberButton.onclick = () => addMemberItem();

    function openMembersModal(id) {
        const equipe = teams.find(t => t.id === id);
        if (equipe) {
            currentEquipeMembersNameSpan.textContent = equipe.name;
            membersEquipeIdInput.value = equipe.id;
            renderMembersList(equipe.members);
            openModal(membersModal);
        }
    }

    if(membersForm) membersForm.onsubmit = (e) => {
        e.preventDefault();
        const id = membersEquipeIdInput.value;
        const equipe = teams.find(t => t.id === id);
        if (equipe) {
            const newMembers = [];
            membersListDiv.querySelectorAll('.member-item').forEach(item => {
                const name = item.querySelector('.member-name').value.trim();
                const memberId = item.querySelector('.member-id').value.trim();
                if (name) newMembers.push({ name, id: memberId });
            });
            equipe.members = newMembers;
            localStorage.setItem('teams', JSON.stringify(teams));
            renderTeamsTable();
            closeModal(membersModal);
        }
    };

    function populateModalitiesCheckboxes(equipeModalities = []) {
        availableModalitiesCheckboxesDiv.innerHTML = '';
        const ul = document.createElement('ul');
        allModalities.forEach(modality => {
            const isChecked = equipeModalities && equipeModalities.includes(modality.name);
            const li = document.createElement('li');
            const label = document.createElement('label');
            label.innerHTML = `<input type="checkbox" value="${modality.name}" ${isChecked ? 'checked' : ''}> ${modality.name}`;
            li.appendChild(label);
            ul.appendChild(li);
        });
        availableModalitiesCheckboxesDiv.appendChild(ul);
    }

    function openAssocModalidadeModal(equipeId) {
        const equipe = teams.find(t => t.id === equipeId);
        if (equipe) {
            currentEquipeAssocNameSpan.textContent = equipe.name;
            assocModalidadeEquipeIdInput.value = equipe.id;
            populateModalitiesCheckboxes(equipe.associatedModalities);
            openModal(assocModalidadeModal);
        }
    }

    if(assocModalidadeForm) assocModalidadeForm.onsubmit = (e) => {
        e.preventDefault();
        const id = assocModalidadeEquipeIdInput.value;
        const equipe = teams.find(t => t.id === id);
        if (equipe) {
            equipe.associatedModalities = Array.from(availableModalitiesCheckboxesDiv.querySelectorAll('input:checked')).map(cb => cb.value);
            localStorage.setItem('teams', JSON.stringify(teams));
            closeModal(assocModalidadeModal);
        }
    };

    function openDeleteConfirmModal(id) {
        const equipe = teams.find(t => t.id === id);
        if (equipe) {
            currentEquipeIdToDelete = id;
            equipeToDeleteNameSpan.textContent = equipe.name;
            openModal(deleteConfirmModal);
        }
    }

    if(confirmDeleteBtn) confirmDeleteBtn.onclick = () => {
        if (currentEquipeIdToDelete) {
            teams = teams.filter(t => t.id !== currentEquipeIdToDelete);
            localStorage.setItem('teams', JSON.stringify(teams));
            renderTeamsTable();
            closeModal(deleteConfirmModal);
            currentEquipeIdToDelete = null;
        }
    };

    if(cancelDeleteBtn) cancelDeleteBtn.onclick = () => {
        closeModal(deleteConfirmModal);
        currentEquipeIdToDelete = null;
    };

    closeButtons.forEach(button => {
        button.onclick = (e) => closeModal(e.target.closest('.modal'));
    });
    window.onclick = (event) => {
        if (event.target.classList.contains('modal')) closeModal(event.target);
    };

    loadTeams();
});