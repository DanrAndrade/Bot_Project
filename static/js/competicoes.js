document.addEventListener('DOMContentLoaded', function() {
    // Referências aos elementos do DOM
    const competitionsTableBody = document.getElementById('competitions-table-body');
    const competitionModal = document.getElementById('competition-modal');
    const paramsModal = document.getElementById('params-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const openCreateCompetitionModalBtn = document.getElementById('open-create-competition-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');
    const competitionForm = document.getElementById('competition-form');
    const paramsForm = document.getElementById('params-form');
    const competitionIdInput = document.getElementById('competition-id');
    const competitionNameInput = document.getElementById('competition-name');
    const competitionDateInput = document.getElementById('competition-date');
    const competitionDescriptionInput = document.getElementById('competition-description');
    const competitionModalitySelect = document.getElementById('competition-modality-select');
    const competitionParticipatingTeamsDiv = document.getElementById('competition-participating-teams');
    const paramsCompetitionIdInput = document.getElementById('params-competition-id');
    const currentCompetitionNameSpan = document.getElementById('current-competition-name');
    const paramRulesDescriptionInput = document.getElementById('param-rules-description');
    const paramScoringTypeInput = document.getElementById('param-scoring-type');
    const paramMaxTeamsInput = document.getElementById('param-max-teams');
    const competitionToDeleteNameSpan = document.getElementById('competition-to-delete-name');
    const confirmDeleteBtn = document.getElementById('confirm-delete');
    const cancelDeleteBtn = document.getElementById('cancel-delete');

    let competitions = [];
    let currentCompetitionIdToDelete = null;

    const allModalities = ['Sumô Robótico', 'Seguidor de Linha', 'Robô Resgate', 'Dança de Robôs', 'Futebol de Robôs', 'Corrida de Robôs'].sort();
    const allTeams = ['Equipe Alpha', 'RoboMasters', 'Tech Titans', 'Cybernetic Squad', 'Mecatrônicos IFBA', 'Engenheiros do Futuro', 'Os Robóticos', 'Byte Busters'].sort();

    function loadCompetitions() {
        competitions = JSON.parse(localStorage.getItem('competitions')) || [
            { id: '1', name: 'Olimpíada de Robótica 2025', date: '2025-10-20', description: 'Grande evento anual.', status: 'active',
              params: { modalityName: 'Sumô Robótico', rulesDescription: 'Robôs de até 500g, fora da arena.', scoringType: 'Pontos por vitória', maxTeams: 16, participatingTeams: ['Equipe Alpha', 'RoboMasters'] }
            },
            { id: '2', name: 'Guerra de Robôs - Ed. Bahia', date: '2025-11-15', description: 'Batalha de robôs destrutiva.', status: 'inactive',
              params: { modalityName: 'Combate', rulesDescription: 'Último robô funcional vence.', scoringType: 'Eliminação', maxTeams: 8, participatingTeams: ['Tech Titans'] }
            }
        ];
        renderCompetitionsTable();
    }

    function renderCompetitionsTable() {
        if (!competitionsTableBody) return;
        competitionsTableBody.innerHTML = '';
        competitions.forEach(comp => {
            const row = competitionsTableBody.insertRow();
            row.dataset.id = comp.id;
            
            const cellName = row.insertCell();
            cellName.textContent = comp.name;
            cellName.dataset.label = "Nome";

            const cellDate = row.insertCell();
            cellDate.textContent = comp.date;
            cellDate.dataset.label = "Data";

            const cellStatus = row.insertCell();
            cellStatus.innerHTML = `<span class="status-badge status-${comp.status}">${comp.status === 'active' ? 'Ativa' : 'Inativa'}</span>`;
            cellStatus.dataset.label = "Status";
            
            const actionsCell = row.insertCell();
            actionsCell.classList.add('action-buttons-cell');
            actionsCell.dataset.label = "Ações";
            actionsCell.innerHTML = `
                <button class="action-icon-button edit-competition-button" data-id="${comp.id}" title="Editar Competição"><i class="fas fa-edit"></i></button>
                <button class="action-icon-button params-competition-button" data-id="${comp.id}" title="Definir Parâmetros Detalhados"><i class="fas fa-cog"></i></button>
                <label class="toggle-switch">
                    <input type="checkbox" class="toggle-status-input" data-id="${comp.id}" ${comp.status === 'active' ? 'checked' : ''}>
                    <span class="slider round"></span>
                </label>
                <button class="action-icon-button delete-competition-button" data-id="${comp.id}" title="Excluir Competição"><i class="fas fa-trash-alt"></i></button>
            `;
        });
        addTableEventListeners();
    }

    function addTableEventListeners() {
        document.querySelectorAll('.edit-competition-button').forEach(button => {
            button.onclick = (e) => openEditCompetitionModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.params-competition-button').forEach(button => {
            button.onclick = (e) => openParamsModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.toggle-status-input').forEach(input => {
            input.onchange = (e) => toggleCompetitionStatus(e.currentTarget.dataset.id, e.currentTarget.checked);
        });
        document.querySelectorAll('.delete-competition-button').forEach(button => {
            button.onclick = (e) => openDeleteConfirmModal(e.currentTarget.dataset.id);
        });
    }

    function openModal(modal) {
        if (modal) {
            modal.style.display = 'flex';
            gsap.fromTo(modal.querySelector('.modal-content'), { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' });
        }
    }

    function closeModal(modal) {
        if (modal) {
            gsap.to(modal.querySelector('.modal-content'), { 
                opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in',
                onComplete: () => { modal.style.display = 'none'; }
            });
        }
    }

    if(openCreateCompetitionModalBtn) openCreateCompetitionModalBtn.onclick = () => {
        competitionForm.reset();
        competitionIdInput.value = '';
        document.getElementById('modal-title').textContent = 'Criar Nova Competição';
        populateModalityAndTeamsInMainModal();
        openModal(competitionModal);
    };

    closeButtons.forEach(button => {
        button.onclick = (e) => closeModal(e.target.closest('.modal'));
    });
    window.onclick = (event) => {
        if (event.target.classList.contains('modal')) closeModal(event.target);
    };

    function populateModalityAndTeamsInMainModal(selectedModality = '', selectedTeams = []) {
        competitionModalitySelect.innerHTML = '<option value="">Selecione uma Modalidade</option>';
        allModalities.forEach(modality => {
            const option = document.createElement('option');
            option.value = modality;
            option.textContent = modality;
            if (modality === selectedModality) option.selected = true;
            competitionModalitySelect.appendChild(option);
        });
        competitionParticipatingTeamsDiv.innerHTML = '';
        const ul = document.createElement('ul');
        allTeams.forEach(team => {
            const isChecked = selectedTeams && selectedTeams.includes(team);
            const li = document.createElement('li');
            const label = document.createElement('label');
            label.innerHTML = `<input type="checkbox" value="${team}" ${isChecked ? 'checked' : ''}> ${team}`;
            li.appendChild(label);
            ul.appendChild(li);
        });
        competitionParticipatingTeamsDiv.appendChild(ul);
    }

    function openEditCompetitionModal(id) {
        const competition = competitions.find(comp => comp.id === id);
        if (competition) {
            competitionIdInput.value = competition.id;
            competitionNameInput.value = competition.name;
            competitionDateInput.value = competition.date;
            competitionDescriptionInput.value = competition.description;
            document.getElementById('modal-title').textContent = `Editar Competição: ${competition.name}`;
            populateModalityAndTeamsInMainModal(competition.params.modalityName, competition.params.participatingTeams);
            openModal(competitionModal);
        }
    }

    if(competitionForm) competitionForm.onsubmit = (e) => {
        e.preventDefault();
        const id = competitionIdInput.value;
        const name = competitionNameInput.value;
        const date = competitionDateInput.value;
        const description = competitionDescriptionInput.value;
        const modality = competitionModalitySelect.value;
        const selectedTeams = Array.from(competitionParticipatingTeamsDiv.querySelectorAll('input[type="checkbox"]:checked')).map(checkbox => checkbox.value);
        const newOrUpdatedParams = { modalityName: modality, participatingTeams: selectedTeams };
        if (id) {
            const index = competitions.findIndex(comp => comp.id === id);
            if (index !== -1) {
                competitions[index] = { ...competitions[index], name, date, description, params: { ...competitions[index].params, ...newOrUpdatedParams } };
            }
        } else {
            const newId = (competitions.length > 0 ? Math.max(...competitions.map(c => parseInt(c.id))) + 1 : 1).toString();
            competitions.push({ id: newId, name, date, description, status: 'inactive', params: newOrUpdatedParams });
        }
        localStorage.setItem('competitions', JSON.stringify(competitions));
        renderCompetitionsTable();
        closeModal(competitionModal);
    };

    function openParamsModal(id) {
        const competition = competitions.find(comp => comp.id === id);
        if (competition) {
            paramsCompetitionIdInput.value = competition.id;
            currentCompetitionNameSpan.textContent = competition.name;
            const params = competition.params || {};
            paramRulesDescriptionInput.value = params.rulesDescription || '';
            paramScoringTypeInput.value = params.scoringType || '';
            paramMaxTeamsInput.value = params.maxTeams || '';
            openModal(paramsModal);
        }
    }

    if (paramsForm) paramsForm.onsubmit = (e) => {
        e.preventDefault();
        const id = paramsCompetitionIdInput.value;
        const competition = competitions.find(comp => comp.id === id);
        if (competition) {
            if (!competition.params) competition.params = {};
            competition.params.rulesDescription = paramRulesDescriptionInput.value;
            competition.params.scoringType = paramScoringTypeInput.value;
            competition.params.maxTeams = parseInt(paramMaxTeamsInput.value) || 0;
            localStorage.setItem('competitions', JSON.stringify(competitions));
            closeModal(paramsModal);
        }
    };

    function toggleCompetitionStatus(id, isChecked) {
        const competition = competitions.find(comp => comp.id === id);
        if (competition) {
            competition.status = isChecked ? 'active' : 'inactive';
            localStorage.setItem('competitions', JSON.stringify(competitions));
            const row = document.querySelector(`tr[data-id="${id}"]`);
            if (row) {
                const statusBadge = row.querySelector('.status-badge');
                const oldStatus = isChecked ? 'inactive' : 'active';
                const newStatus = isChecked ? 'active' : 'inactive';
                statusBadge.classList.remove(`status-${oldStatus}`);
                statusBadge.classList.add(`status-${newStatus}`);
                statusBadge.textContent = isChecked ? 'Ativa' : 'Inativa';
            }
        }
    }

    function openDeleteConfirmModal(id) {
        const competition = competitions.find(comp => comp.id === id);
        if (competition) {
            currentCompetitionIdToDelete = id;
            competitionToDeleteNameSpan.textContent = competition.name;
            openModal(deleteConfirmModal);
        }
    }

    if (confirmDeleteBtn) confirmDeleteBtn.onclick = () => {
        if (currentCompetitionIdToDelete) {
            competitions = competitions.filter(comp => comp.id !== currentCompetitionIdToDelete);
            localStorage.setItem('competitions', JSON.stringify(competitions));
            renderCompetitionsTable();
            closeModal(deleteConfirmModal);
            currentCompetitionIdToDelete = null;
        }
    };

    if (cancelDeleteBtn) cancelDeleteBtn.onclick = () => {
        closeModal(deleteConfirmModal);
        currentCompetitionIdToDelete = null;
    };

    loadCompetitions();
});