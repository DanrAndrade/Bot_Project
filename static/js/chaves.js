
document.addEventListener('DOMContentLoaded', async () => {
    const root = document.getElementById('bracket-root');
    const apiUrl = root.dataset.apiUrl;

    // Modal Elements
    const modal = document.getElementById('match-modal');
    const closeBtn = document.querySelector('.close-button');
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');

    // Result Form Elements
    const resultForm = document.getElementById('match-result-form');
    const matchIdInput = document.getElementById('match-id');
    const teamAOption = document.getElementById('team-a-option');
    const teamBOption = document.getElementById('team-b-option');
    const winnerAInput = document.getElementById('winner-a');
    const winnerBInput = document.getElementById('winner-b');
    const teamAName = document.getElementById('team-a-name');
    const teamBName = document.getElementById('team-b-name');
    const statusSelect = document.getElementById('match-status');
    const detailsInput = document.getElementById('match-details');

    // Penalty Form Elements
    const penaltyForm = document.getElementById('add-penalty-form');
    const penaltyTeamSelect = document.getElementById('penalty-team-select');

    let currentMatchData = null;

    closeBtn.onclick = () => modal.style.display = 'none';
    window.onclick = (e) => { if (e.target == modal) modal.style.display = 'none'; };

    // Tabs Logic
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
        });
    });

    try {
        await loadBracket();
    } catch (e) {
        console.error(e);
        root.innerHTML = `<p class="error">Erro ao carregar chaves.</p>`;
    }

    async function loadBracket() {
        const response = await fetch(apiUrl);
        const result = await response.json();

        if (result.status === 'sucesso') {
            renderBracket(result.matches);
        } else {
            root.innerHTML = `<p class="error">Erro: ${result.message}</p>`;
        }
    }

    function renderBracket(matches) {
        if (!matches || matches.length === 0) {
            root.innerHTML = '<p>Nenhuma partida gerada. Use o botão "Gerar Chaves".</p>';
            return;
        }

        const rounds = {};
        matches.forEach(m => {
            if (!rounds[m.rodada]) rounds[m.rodada] = [];
            rounds[m.rodada].push(m);
        });

        const bracketDiv = document.createElement('div');
        bracketDiv.className = 'bracket';

        Object.keys(rounds).sort((a, b) => a - b).forEach(rKey => {
            const roundMatches = rounds[rKey];
            const roundDiv = document.createElement('div');
            roundDiv.className = 'round';
            roundDiv.dataset.round = rKey;
            roundDiv.innerHTML = `<h3 class="round-title">Rodada ${rKey}</h3>`;

            roundMatches.forEach(match => {
                const card = createMatchCard(match);
                roundDiv.appendChild(card);
            });

            bracketDiv.appendChild(roundDiv);
        });

        root.innerHTML = '';
        root.appendChild(bracketDiv);

        gsap.from('.match-card', {
            opacity: 0, y: 20, stagger: 0.1, duration: 0.5, ease: 'power2.out'
        });
    }

    function createMatchCard(match) {
        const div = document.createElement('div');
        div.className = 'match-card';
        // Adiciona evento de clique para abrir modal
        div.onclick = () => openMatchModal(match);

        const teamA = match.equipe_a;
        const teamB = match.equipe_b;
        const winnerId = match.vencedor_id;

        const getClass = (team) => {
            if (!team) return '';
            if (winnerId && team.id === winnerId) return 'winner';
            if (winnerId && team.id !== winnerId) return 'loser';
            return '';
        };

        div.innerHTML = `
            <div class="match-info">#${match.numero} <span class="match-status">${match.status}</span></div>
            <div class="team ${getClass(teamA)}">
                <span class="team-name">${teamA ? teamA.nome : 'Aguardando...'}</span>
            </div>
            <div class="team ${getClass(teamB)}">
                <span class="team-name">${teamB ? teamB.nome : 'Aguardando...'}</span>
            </div>
        `;
        return div;
    }

    function openMatchModal(match) {
        currentMatchData = match;
        modal.style.display = 'block';

        // Populate Result Tab
        matchIdInput.value = match.id;
        teamAName.textContent = match.equipe_a ? match.equipe_a.nome : 'Aguardando...';
        teamBName.textContent = match.equipe_b ? match.equipe_b.nome : 'Aguardando...';

        winnerAInput.value = match.equipe_a ? match.equipe_a.id : '';
        winnerBInput.value = match.equipe_b ? match.equipe_b.id : '';

        // Disable winner selection if teams not defined
        winnerAInput.disabled = !match.equipe_a;
        winnerBInput.disabled = !match.equipe_b;

        // Set current winner
        if (match.vencedor_id && match.equipe_a && match.vencedor_id === match.equipe_a.id) {
            winnerAInput.checked = true;
        } else if (match.vencedor_id && match.equipe_b && match.vencedor_id === match.equipe_b.id) {
            winnerBInput.checked = true;
        } else {
            winnerAInput.checked = false;
            winnerBInput.checked = false;
        }

        statusSelect.value = match.status;
        detailsInput.value = match.detalhes_resultado || ''; // Field might be missing in basic JSON, ensure backend sends it or ignore

        // Populate Penalty Tab Team Select
        penaltyTeamSelect.innerHTML = '';
        if (match.equipe_a) {
            const opt = document.createElement('option');
            opt.value = match.equipe_a.id;
            opt.textContent = match.equipe_a.nome;
            penaltyTeamSelect.appendChild(opt);
        }
        if (match.equipe_b) {
            const opt = document.createElement('option');
            opt.value = match.equipe_b.id;
            opt.textContent = match.equipe_b.nome;
            penaltyTeamSelect.appendChild(opt);
        }

        // Populate Penalties List
        const penaltiesList = document.getElementById('penalties-list');
        penaltiesList.innerHTML = '';

        if (match.penalidades && match.penalidades.length > 0) {
            match.penalidades.forEach(p => {
                const div = document.createElement('div');
                div.className = 'penalty-item';
                div.style.borderBottom = '1px solid #eee';
                div.style.padding = '8px 0';
                div.innerHTML = `
                    <strong>${p.equipe_nome}</strong> - <span style="color:red">${p.tipo}</span><br>
                    <small>${p.motivo} (${p.valor} pts)</small>
                `;
                penaltiesList.appendChild(div);
            });
        } else {
            penaltiesList.innerHTML = '<p class="text-muted">Nenhuma penalidade registrada.</p>';
        }
    }

    // Handle Result Submission
    resultForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const winnerId = document.querySelector('input[name="winner"]:checked')?.value;
        const status = statusSelect.value;
        const details = detailsInput.value;

        try {
            const res = await fetch(`/api/partidas/${currentMatchData.id}/resultado/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    vencedor_id: winnerId ? parseInt(winnerId) : null,
                    status: status,
                    detalhes_resultado: details
                })
            });
            const data = await res.json();
            if (data.status === 'sucesso') {
                alert('Resultado salvo!');
                modal.style.display = 'none';
                loadBracket(); // Reload to show updates
            } else {
                alert('Erro: ' + data.message);
            }
        } catch (err) {
            alert('Erro de conexão');
            console.error(err);
        }
    });

    // Handle Penalty Submission
    penaltyForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const teamId = penaltyTeamSelect.value;
        const type = document.getElementById('penalty-type').value;
        const points = document.getElementById('penalty-points').value;
        const reason = document.getElementById('penalty-reason').value;

        try {
            const res = await fetch(`/api/partidas/${currentMatchData.id}/penalidade/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    equipe_id: teamId,
                    tipo: type,
                    valor_pontos: points,
                    motivo: reason
                })
            });
            const data = await res.json();
            if (data.status === 'sucesso') {
                alert('Penalidade aplicada!');
                // Clear form
                document.getElementById('penalty-reason').value = '';
                document.getElementById('penalty-points').value = 0;
            } else {
                alert('Erro: ' + data.message);
            }
        } catch (err) {
            alert('Erro de conexão ao aplicar penalidade');
        }
    });
});
