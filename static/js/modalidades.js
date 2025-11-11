document.addEventListener('DOMContentLoaded', function() {
    // Referências aos elementos do DOM
    const modalitiesTableBody = document.getElementById('modalities-table-body');
    const modalidadeModal = document.getElementById('modalidade-modal');
    const rulesModal = document.getElementById('rules-modal');
    const criteriaModal = document.getElementById('criteria-modal');
    const assocCompetitionsModal = document.getElementById('assoc-competitions-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const openCreateModalidadeModalBtn = document.getElementById('open-create-modalidade-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');
    const modalidadeForm = document.getElementById('modalidade-form');
    const rulesForm = document.getElementById('rules-form');
    const criteriaForm = document.getElementById('criteria-form');
    const modalidadeIdInput = document.getElementById('modalidade-id');
    const modalidadeModalTitle = document.getElementById('modalidade-modal-title');
    const modalidadeNameInput = document.getElementById('modalidade-name');
    const modalidadeDescriptionInput = document.getElementById('modalidade-description');
    const modalidadeRoundsInput = document.getElementById('modalidade-rounds');
    const modalidadeStatusSelect = document.getElementById('modalidade-status');
    const currentModalidadeRulesNameSpan = document.getElementById('current-modalidade-rules-name');
    const rulesModalidadeIdInput = document.getElementById('rules-modalidade-id');
    const rulesDescriptionInput = document.getElementById('rules-description');
    const currentModalidadeCriteriaNameSpan = document.getElementById('current-modalidade-criteria-name');
    const criteriaModalidadeIdInput = document.getElementById('criteria-modalidade-id');
    const criteriaListDiv = document.getElementById('criteria-list');
    const addCriterionButton = document.getElementById('add-criterion-button');
    const currentModalidadeAssocNameSpan = document.getElementById('current-modalidade-assoc-name');
    const assocModalidadeIdInput = document.getElementById('assoc-modalidade-id');
    const associatedCompetitionsUl = document.getElementById('associated-competitions-ul');
    const noAssocCompetitionsMessage = document.getElementById('no-assoc-competitions-message');
    const modalidadeToDeleteNameSpan = document.getElementById('modalidade-to-delete-name');
    const confirmDeleteBtn = document.getElementById('confirm-delete');
    const cancelDeleteBtn = document.getElementById('cancel-delete');

    let modalities = [];
    let currentModalidadeIdToDelete = null;

    const allCompetitions = JSON.parse(localStorage.getItem('competitions')) || [];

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

    function loadModalities() {
        modalities = JSON.parse(localStorage.getItem('modalities')) || [
            { id: '1', name: 'Sumô Robótico', description: 'Robôs buscam empurrar o oponente para fora da arena.', status: 'active', numRounds: 3,
              rules: 'Dois robôs se enfrentam em um dohyo circular. O primeiro a sair ou ser imobilizado perde. Sem armas ou adesivos.',
              criteria: [{ name: 'Empurrão Limpo', value: 10 }, { name: 'Saída Forçada', value: 5 }]
            },
            { id: '2', name: 'Seguidor de Linha', description: 'Robôs devem seguir uma linha preta no menor tempo.', status: 'active', numRounds: 2,
              rules: 'Robôs autônomos seguem uma linha preta em uma pista. Obstáculos e bifurcações podem estar presentes. O tempo é o critério principal.',
              criteria: [{ name: 'Conclusão da Pista', value: 50 }, { name: 'Menor Tempo (bônus)', value: 20 }]
            }
        ];
        renderModalitiesTable();
    }

    function renderModalitiesTable() {
        if (!modalitiesTableBody) return;
        modalitiesTableBody.innerHTML = '';
        modalities.forEach(mod => {
            const row = modalitiesTableBody.insertRow();
            
            const cellName = row.insertCell();
            cellName.textContent = mod.name;
            cellName.dataset.label = "Nome";

            const cellDesc = row.insertCell();
            cellDesc.textContent = mod.description;
            cellDesc.dataset.label = "Descrição";

            const cellStatus = row.insertCell();
            cellStatus.innerHTML = `<span class="status-badge status-${mod.status}">${mod.status === 'active' ? 'Ativa' : 'Inativa'}</span>`;
            cellStatus.dataset.label = "Status";
            
            const actionsCell = row.insertCell();
            actionsCell.classList.add('action-buttons-cell');
            actionsCell.dataset.label = "Ações";
            actionsCell.innerHTML = `
                <button class="action-icon-button edit-modalidade-button" data-id="${mod.id}" title="Editar Modalidade"><i class="fas fa-edit"></i></button>
                <button class="action-icon-button rules-button" data-id="${mod.id}" title="Definir Regras de Apuração"><i class="fas fa-file-alt"></i></button>
                <button class="action-icon-button criteria-button" data-id="${mod.id}" title="Definir Critérios de Pontuação"><i class="fas fa-list-ol"></i></button>
                <button class="action-icon-button assoc-competitions-button" data-id="${mod.id}" title="Ver Competições Associadas"><i class="fas fa-link"></i></button>
                <button class="action-icon-button delete-modalidade-button" data-id="${mod.id}" title="Excluir Modalidade"><i class="fas fa-trash-alt"></i></button>
            `;
        });
        addTableEventListeners();
    }

    function addTableEventListeners() {
        document.querySelectorAll('.edit-modalidade-button').forEach(button => {
            button.onclick = (e) => openEditModalidadeModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.rules-button').forEach(button => {
            button.onclick = (e) => openRulesModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.criteria-button').forEach(button => {
            button.onclick = (e) => openCriteriaModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.assoc-competitions-button').forEach(button => {
            button.onclick = (e) => openAssocCompetitionsModal(e.currentTarget.dataset.id);
        });
        document.querySelectorAll('.delete-modalidade-button').forEach(button => {
            button.onclick = (e) => openDeleteConfirmModal(e.currentTarget.dataset.id);
        });
    }

    if(openCreateModalidadeModalBtn) openCreateModalidadeModalBtn.onclick = () => {
        modalidadeForm.reset();
        modalidadeIdInput.value = '';
        modalidadeRoundsInput.value = 1;
        modalidadeModalTitle.textContent = 'Criar Nova Modalidade';
        openModal(modalidadeModal);
    };

    function openEditModalidadeModal(id) {
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            modalidadeIdInput.value = modalidade.id;
            modalidadeNameInput.value = modalidade.name;
            modalidadeDescriptionInput.value = modalidade.description;
            modalidadeRoundsInput.value = modalidade.numRounds || 1;
            modalidadeStatusSelect.value = modalidade.status;
            modalidadeModalTitle.textContent = `Editar Modalidade: ${modalidade.name}`;
            openModal(modalidadeModal);
        }
    }

    if(modalidadeForm) modalidadeForm.onsubmit = (e) => {
        e.preventDefault();
        const id = modalidadeIdInput.value;
        const name = modalidadeNameInput.value.trim();
        const description = modalidadeDescriptionInput.value.trim();
        const numRounds = parseInt(modalidadeRoundsInput.value, 10);
        const status = modalidadeStatusSelect.value;
        if (!name || isNaN(numRounds) || numRounds < 1) {
            alert('Por favor, preencha o nome e um número de rodadas válido (mínimo 1).');
            return;
        }
        if (id) {
            const index = modalities.findIndex(mod => mod.id === id);
            if (index !== -1) {
                modalities[index] = { ...modalities[index], name, description, numRounds, status };
            }
        } else {
            const newId = (modalities.length > 0 ? Math.max(...modalities.map(m => parseInt(m.id))) + 1 : 1).toString();
            modalities.push({ id: newId, name, description, numRounds, status, rules: '', criteria: [] });
        }
        localStorage.setItem('modalities', JSON.stringify(modalities));
        renderModalitiesTable();
        closeModal(modalidadeModal);
    };

    function openRulesModal(id) {
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            currentModalidadeRulesNameSpan.textContent = modalidade.name;
            rulesModalidadeIdInput.value = modalidade.id;
            rulesDescriptionInput.value = modalidade.rules || '';
            openModal(rulesModal);
        }
    }

    if(rulesForm) rulesForm.onsubmit = (e) => {
        e.preventDefault();
        const id = rulesModalidadeIdInput.value;
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            modalidade.rules = rulesDescriptionInput.value;
            localStorage.setItem('modalities', JSON.stringify(modalities));
            closeModal(rulesModal);
        }
    };

    function renderCriteriaList(criteria) {
        criteriaListDiv.innerHTML = '';
        (criteria || []).forEach(criterion => addCriterionItem(criterion.name, criterion.value));
    }

    function addCriterionItem(name = '', value = '') {
        const criterionItem = document.createElement('div');
        criterionItem.classList.add('criterion-item');
        criterionItem.innerHTML = `<input type="text" class="criterion-name" placeholder="Nome do Critério" value="${name}"><input type="number" class="criterion-value" placeholder="Pontos" min="0" value="${value}"><button type="button" class="remove-criterion-button"><i class="fas fa-times"></i></button>`;
        criteriaListDiv.appendChild(criterionItem);
        criterionItem.querySelector('.remove-criterion-button').onclick = () => criterionItem.remove();
    }

    if(addCriterionButton) addCriterionButton.onclick = () => addCriterionItem();

    function openCriteriaModal(id) {
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            currentModalidadeCriteriaNameSpan.textContent = modalidade.name;
            criteriaModalidadeIdInput.value = modalidade.id;
            renderCriteriaList(modalidade.criteria);
            openModal(criteriaModal);
        }
    }

    if(criteriaForm) criteriaForm.onsubmit = (e) => {
        e.preventDefault();
        const id = criteriaModalidadeIdInput.value;
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            const newCriteria = [];
            criteriaListDiv.querySelectorAll('.criterion-item').forEach(item => {
                const name = item.querySelector('.criterion-name').value.trim();
                const value = parseInt(item.querySelector('.criterion-value').value);
                if (name && !isNaN(value)) newCriteria.push({ name, value });
            });
            modalidade.criteria = newCriteria;
            localStorage.setItem('modalities', JSON.stringify(modalities));
            closeModal(criteriaModal);
        }
    };

    function openAssocCompetitionsModal(modalidadeId) {
        const modalidade = modalities.find(mod => mod.id === modalidadeId);
        if (modalidade) {
            currentModalidadeAssocNameSpan.textContent = modalidade.name;
            assocModalidadeIdInput.value = modalidade.id;
            associatedCompetitionsUl.innerHTML = '';
            let foundAssociations = false;
            allCompetitions.forEach(comp => {
                if (comp.params && comp.params.modalityName === modalidade.name) {
                    const li = document.createElement('li');
                    li.textContent = `${comp.name} (${comp.date})`;
                    associatedCompetitionsUl.appendChild(li);
                    foundAssociations = true;
                }
            });
            noAssocCompetitionsMessage.style.display = foundAssociations ? 'none' : 'block';
            openModal(assocCompetitionsModal);
        }
    }

    function openDeleteConfirmModal(id) {
        const modalidade = modalities.find(mod => mod.id === id);
        if (modalidade) {
            currentModalidadeIdToDelete = id;
            modalidadeToDeleteNameSpan.textContent = modalidade.name;
            openModal(deleteConfirmModal);
        }
    }

    if(confirmDeleteBtn) confirmDeleteBtn.onclick = () => {
        if (currentModalidadeIdToDelete) {
            modalities = modalities.filter(mod => mod.id !== currentModalidadeIdToDelete);
            localStorage.setItem('modalities', JSON.stringify(modalities));
            renderModalitiesTable();
            closeModal(deleteConfirmModal);
            currentModalidadeIdToDelete = null;
        }
    };

    if(cancelDeleteBtn) cancelDeleteBtn.onclick = () => {
        closeModal(deleteConfirmModal);
        currentModalidadeIdToDelete = null;
    };

    closeButtons.forEach(button => {
        button.onclick = (e) => closeModal(e.target.closest('.modal'));
    });
    window.onclick = (event) => {
        if (event.target.classList.contains('modal')) closeModal(event.target);
    };

    loadModalities();
});