document.addEventListener('DOMContentLoaded', function() {
    // Elementos do DOM
    const competitionsPointsTableBody = document.getElementById('competitions-points-table-body');
    const manageScoresModal = document.getElementById('manage-scores-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');
    const currentCompNameDisplay = document.getElementById('current-comp-name-display');
    const manageScoresCompIdInput = document.getElementById('manage-scores-comp-id');
    const roundsAccordionContainer = document.getElementById('rounds-accordion-container');
    const saveAllScoresButton = document.getElementById('save-all-scores-button');

    // DADOS DE EXEMPLO INTERNOS (garante que a página sempre funcione)
    const demoData = {
        competitions: [
            { id: 'comp1', name: 'Olimpíada de Robótica 2025', numRounds: 3, selectedRoundForScoreboard: 1, params: { modalityName: 'Sumô Robótico', participatingTeams: ['Equipe Alpha', 'RoboMasters'] }, isActiveOnScoreboard: true },
            { id: 'comp2', name: 'Guerra de Robôs', numRounds: 2, selectedRoundForScoreboard: 1, params: { modalityName: 'Combate', participatingTeams: ['Tech Titans', 'Cybernetic Squad'] }, isActiveOnScoreboard: false }
        ],
        modalities: [
            { name: 'Sumô Robótico', criteria: [{name: 'Pontos'}, {name: 'Vitórias'}, {name: 'Derrotas'}] },
            { name: 'Combate', criteria: [{name: 'Pontos'}, {name: 'KOs'}, {name: 'Dano'}] }
        ],
        recordedScores: {
            'comp1': {
                '1': { 'Equipe Alpha': { 'Pontos': 10, 'Vitórias': 2, 'Derrotas': 0 }, 'RoboMasters': { 'Pontos': 8, 'Vitórias': 1, 'Derrotas': 1 } }
            }
        }
    };

    /**
     * Renderiza a tabela de competições.
     */
    function renderCompetitionsPointsTable() {
        if (!competitionsPointsTableBody) return;
        competitionsPointsTableBody.innerHTML = '';
        
        demoData.competitions.forEach(comp => {
            const row = competitionsPointsTableBody.insertRow();
            
            const cellName = row.insertCell();
            cellName.textContent = comp.name;
            cellName.dataset.label = "Competição";

            const cellModality = row.insertCell();
            cellModality.textContent = comp.params.modalityName;
            cellModality.dataset.label = "Modalidade";
            
            const toggleCell = row.insertCell();
            toggleCell.dataset.label = "Exibir no Placar";
            toggleCell.innerHTML = `<label class="toggle-switch"><input type="checkbox" class="placar-toggle" data-id="${comp.id}" ${comp.isActiveOnScoreboard ? 'checked' : ''}><span class="slider"></span></label>`;

            const roundSelectorCell = row.insertCell();
            roundSelectorCell.dataset.label = "Rodada no Placar";
            let roundOptions = '';
            for (let i = 1; i <= comp.numRounds; i++) {
                roundOptions += `<option value="${i}" ${i === comp.selectedRoundForScoreboard ? 'selected' : ''}>Rodada ${i}</option>`;
            }
            roundSelectorCell.innerHTML = `<select class="round-selector" data-id="${comp.id}" ${!comp.isActiveOnScoreboard ? 'disabled' : ''}>${roundOptions}</select>`;
            
            const actionsCell = row.insertCell();
            actionsCell.classList.add('action-buttons-cell');
            actionsCell.dataset.label = "Ações";
            actionsCell.innerHTML = `<button class="action-icon-button manage-points-button" data-id="${comp.id}" title="Gerenciar Pontos"><i class="fas fa-list-ol"></i></button>`;
        });

        addEventListenersToControls();
    }

    /**
     * Adiciona os event listeners para os controles da tabela.
     */
    function addEventListenersToControls() {
        document.querySelectorAll('.manage-points-button').forEach(button => {
            button.onclick = (e) => openManageScoresModal(e.currentTarget.dataset.id);
        });

        document.querySelectorAll('.placar-toggle').forEach(toggle => {
            toggle.addEventListener('change', function() {
                const compId = this.dataset.id;
                if (this.checked) {
                    document.querySelectorAll('.placar-toggle').forEach(otherToggle => {
                        if (otherToggle !== this) otherToggle.checked = false;
                    });
                    demoData.competitions.forEach(c => c.isActiveOnScoreboard = (c.id === compId));
                } else {
                    this.checked = true;
                    alert("Você deve ter pelo menos uma competição ativa no placar.");
                }
                updateRoundSelectorsState();
            });
        });

        document.querySelectorAll('.round-selector').forEach(selector => {
            selector.addEventListener('change', function() {
                const compId = this.dataset.id;
                const newRound = parseInt(this.value, 10);
                const competition = demoData.competitions.find(c => c.id === compId);
                competition.selectedRoundForScoreboard = newRound;
            });
        });
    }

    /**
     * Atualiza o estado dos seletores de rodada.
     */
    function updateRoundSelectorsState() {
        document.querySelectorAll('.placar-toggle').forEach(toggle => {
            const compId = toggle.dataset.id;
            const selector = document.querySelector(`.round-selector[data-id="${compId}"]`);
            if (selector) selector.disabled = !toggle.checked;
        });
    }

    /**
     * Abre o modal para gerenciar as pontuações.
     */
    function openManageScoresModal(compId) {
        const competition = demoData.competitions.find(c => c.id === compId);
        const modality = demoData.modalities.find(m => m.name === competition.params.modalityName);
        if (!competition || !modality) {
            console.error("Dados da competição ou modalidade não encontrados!", compId);
            return;
        }
        
        currentCompNameDisplay.textContent = competition.name;
        manageScoresCompIdInput.value = competition.id;
        roundsAccordionContainer.innerHTML = '';

        for (let i = 1; i <= competition.numRounds; i++) {
            const roundItem = document.createElement('div');
            roundItem.classList.add('rounds-accordion-item');
            roundItem.innerHTML = `
                <div class="accordion-header" data-round="${i}">
                    <span>Rodada ${i}</span>
                    <i class="fas fa-chevron-right"></i>
                </div>
                <div class="accordion-content">
                    <table class="score-table-inside-modal">
                        <thead>
                            <tr>
                                <th>Equipe</th>
                                ${modality.criteria.map(c => `<th>${c.name}</th>`).join('')}
                            </tr>
                        </thead>
                        <tbody data-round="${i}">
                            ${competition.params.participatingTeams.map(team => `
                                <tr>
                                    <td>${team}</td>
                                    ${modality.criteria.map(c => `
                                        <td><input type="number" value="${demoData.recordedScores[compId]?.[i]?.[team]?.[c.name] || 0}" data-team="${team}" data-criterion="${c.name}" data-round="${i}"></td>
                                    `).join('')}
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            roundsAccordionContainer.appendChild(roundItem);
            
            const accordionHeader = roundItem.querySelector('.accordion-header');
            accordionHeader.addEventListener('click', () => {
                const content = accordionHeader.nextElementSibling;
                accordionHeader.classList.toggle('active');
                content.style.display = content.style.display === "block" ? "none" : "block";
            });
        }
        openModal(manageScoresModal);
    }
    
    // Funções auxiliares de modal
    function openModal(modal) {
        if(modal) modal.style.display = 'flex';
    }
    function closeModal(modal) {
        if(modal) modal.style.display = 'none';
    }

    if(saveAllScoresButton) saveAllScoresButton.addEventListener('click', () => {
        const compId = manageScoresCompIdInput.value;
        if (!demoData.recordedScores[compId]) demoData.recordedScores[compId] = {};
        
        roundsAccordionContainer.querySelectorAll('input[type="number"]').forEach(input => {
            const round = input.dataset.round;
            const team = input.dataset.team;
            const criterion = input.dataset.criterion;
            const value = parseFloat(input.value) || 0;

            if (!demoData.recordedScores[compId][round]) demoData.recordedScores[compId][round] = {};
            if (!demoData.recordedScores[compId][round][team]) demoData.recordedScores[compId][round][team] = {};
            demoData.recordedScores[compId][round][team][criterion] = value;
        });

        alert('Pontos salvos com sucesso! (Simulação)');
        closeModal(manageScoresModal);
    });

    closeButtons.forEach(button => {
        button.onclick = () => closeModal(button.closest('.modal'));
    });
    window.onclick = (event) => {
        if (event.target.classList.contains('modal')) closeModal(event.target);
    };

    renderCompetitionsPointsTable();
});