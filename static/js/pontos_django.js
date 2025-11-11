// Arquivo: static/js/pontos_django.js

document.addEventListener('DOMContentLoaded', function() {

    // --- Referências Globais ---
    const competitionsTable = document.getElementById('competitions-points-table');
    const manageScoresModal = document.getElementById('manage-scores-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');

    // --- Modal Gerenciar Pontos ---
    const manageScoresCompIdInput = document.getElementById('manage-scores-comp-id');
    const currentCompNameDisplay = document.getElementById('current-comp-name-display');
    const roundsAccordionContainer = document.getElementById('rounds-accordion-container');
    const saveAllScoresButton = document.getElementById('save-all-scores-button');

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

    // --- Lógica para Abrir Modal Gerenciar Pontos ---
    document.querySelectorAll('.manage-points-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const compId = e.currentTarget.dataset.id;
            if (!competitionsTable) { console.error("Tabela 'competitions-points-table' não encontrada."); return; }
            const detailsUrlTemplate = competitionsTable.dataset.detailsUrlTemplate;
            if (!detailsUrlTemplate) { console.error("URL detalhes pontuação ('data-details-url-template') não encontrada."); return; }
            const detailsUrl = detailsUrlTemplate.replace('0', compId);

            if (roundsAccordionContainer) roundsAccordionContainer.innerHTML = '<p style="text-align: center; padding: 20px;">Carregando dados...</p>';
            openModal(manageScoresModal);

            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                if (!response.ok) throw new Error('Falha ao buscar pontuações.');
                const result = await response.json();

                if (result.status === 'sucesso') {
                    const data = result.data;
                    if (manageScoresCompIdInput) manageScoresCompIdInput.value = data.id;
                    if (currentCompNameDisplay) currentCompNameDisplay.textContent = data.nome;
                    renderScoreAccordion(data); // Renderiza o accordion
                } else {
                    if (roundsAccordionContainer) roundsAccordionContainer.innerHTML = `<p style="text-align: center; color: red; padding: 20px;">Erro: ${result.message}</p>`;
                    console.error('Erro ao carregar pontuações:', result.message);
                }
            } catch (error) {
                console.error('Erro ao buscar pontuações:', error);
                if (roundsAccordionContainer) roundsAccordionContainer.innerHTML = '<p style="text-align: center; color: red; padding: 20px;">Erro de conexão.</p>';
                // Mantém alert para erro crítico de conexão
                alert('Erro de conexão ao buscar pontuações. Verifique o console.');
            }
        });
    });

    // --- Renderiza o Accordion de Rodadas e Pontos ---
    function renderScoreAccordion(data) {
        if (!roundsAccordionContainer) return;
        roundsAccordionContainer.innerHTML = ''; // Limpa

        for (let i = 1; i <= data.num_rodadas; i++) {
            const roundItem = document.createElement('div');
            roundItem.classList.add('rounds-accordion-item');
            const header = document.createElement('div');
            header.classList.add('accordion-header');
            header.dataset.round = i;
            header.innerHTML = `<span>Rodada ${i}</span><i class="fas fa-chevron-right"></i>`;
            const content = document.createElement('div');
            content.classList.add('accordion-content');
            const table = document.createElement('table');
            table.classList.add('score-table-inside-modal');
            const thead = table.createTHead();
            const headerRow = thead.insertRow();
            headerRow.innerHTML = `<th>Equipe</th>` + data.criterios.map(c => `<th>${c.nome}</th>`).join('');
            const tbody = table.createTBody();
            tbody.dataset.round = i;
            data.equipes.forEach(equipe => {
                const row = tbody.insertRow();
                row.insertCell().textContent = equipe.nome;
                data.criterios.forEach(criterio => {
                    const cell = row.insertCell();
                    const scoreValue = data.scores?.[i]?.[equipe.id]?.[criterio.id] ?? ''; // Vazio se não houver pontuação
                    cell.innerHTML = `<input type="number" value="${scoreValue}" placeholder="0" data-round="${i}" data-equipe-id="${equipe.id}" data-criterio-id="${criterio.id}">`;
                });
            });
            content.appendChild(table);
            roundItem.appendChild(header);
            roundItem.appendChild(content);
            roundsAccordionContainer.appendChild(roundItem);

            // Adiciona evento para abrir/fechar accordion
            header.addEventListener('click', () => {
                const isActive = header.classList.toggle('active');
                if (typeof gsap !== 'undefined') {
                    gsap.to(content, { height: isActive ? 'auto' : 0, duration: 0.3, ease: 'power1.inOut', overwrite: 'auto' });
                } else {
                    content.style.display = isActive ? 'block' : 'none'; // Fallback
                }
            });

            // Inicialmente fechado (exceto talvez a primeira rodada)
            if (i !== 1) {
                content.style.height = '0';
                content.style.overflow = 'hidden';
            } else {
                header.classList.add('active');
            }
        } // Fim do loop for
    } // Fim da função renderScoreAccordion

    // --- Lógica para Salvar Todos os Pontos ---
    if (saveAllScoresButton) {
        saveAllScoresButton.onclick = async () => {
            const compId = manageScoresCompIdInput.value;
            if (!competitionsTable) { console.error("Tabela 'competitions-points-table' não encontrada."); return; }
            const saveUrlTemplate = competitionsTable.dataset.saveUrlTemplate;
            if (!saveUrlTemplate) { console.error("URL salvar pontuação ('data-save-url-template') não encontrada."); return; }
            const saveUrl = saveUrlTemplate.replace('0', compId);
            const scoresData = {};
            roundsAccordionContainer.querySelectorAll('input[type="number"]').forEach(input => {
                const round = input.dataset.round; const equipeId = input.dataset.equipeId; const criterioId = input.dataset.criterioId;
                const value = input.value.trim();
                // Envia apenas se valor não for vazio (View tratará como 0 se necessário ou deletará)
                // Incluindo explicitamente o 0
                if (value !== '' || value === '0') {
                    if (!scoresData[round]) scoresData[round] = {}; if (!scoresData[round][equipeId]) scoresData[round][equipeId] = {};
                    scoresData[round][equipeId][criterioId] = value;
                }
            });
            try {
                const response = await fetch(saveUrl, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ scores: scoresData }) });
                if (!response.ok) throw new Error(`Falha ao salvar: ${response.statusText}`);
                const result = await response.json();
                if (result.status === 'sucesso') {
                    closeModal(manageScoresModal);
                    // Não mostra alert de sucesso, a mensagem virá via Django Messages (precisa recarregar ou implementar JS para exibir)
                    // Idealmente, recarregaríamos a lista ou exibiríamos a mensagem Django via JS
                    // Por enquanto, apenas fechamos o modal.
                } else {
                    console.error('Erro ao salvar:', result.message);
                    // Poderíamos exibir o erro dentro do modal
                    alert('Erro ao salvar: ' + result.message); // Mantendo alerta para erros da API
                }
            } catch (error) {
                console.error('Erro ao salvar pontuações:', error);
                alert('Erro de conexão ao salvar.'); // Mantido alert de conexão
            }
        };
    }

    // --- Lógica do Toggle "Exibir no Placar" ---
    document.querySelectorAll('.placar-toggle').forEach(toggle => {
        toggle.addEventListener('change', async (e) => {
            const input = e.currentTarget; const compId = input.dataset.id; const isActive = input.checked;
            if (!competitionsTable) return; const urlTemplate = competitionsTable.dataset.setPlacarStatusUrlTemplate; if (!urlTemplate) return; const url = urlTemplate.replace('0', compId);
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ is_active: isActive }) });
                if (!response.ok) throw new Error('Falha status placar.');
                const result = await response.json();
                if (result.status === 'sucesso') {
                    document.querySelectorAll('.placar-toggle').forEach(otherToggle => {
                        if (otherToggle !== input) otherToggle.checked = false;
                        const otherCompId = otherToggle.dataset.id;
                        const selector = document.querySelector(`.round-selector[data-id="${otherCompId}"]`);
                        if (selector) selector.disabled = !otherToggle.checked;
                    });
                } else { console.error('Erro:', result.message); input.checked = !isActive; } // Removido alert
            } catch (error) { console.error('Erro placar status:', error); alert('Erro de conexão.'); input.checked = !isActive; } // Mantido alert de conexão
        });
    });

    // --- Lógica do Selector "Rodada no Placar" ---
    document.querySelectorAll('.round-selector').forEach(selector => {
        selector.addEventListener('change', async (e) => {
            const select = e.currentTarget; const compId = select.dataset.id; const selectedRound = select.value;
            if (!competitionsTable) return; const urlTemplate = competitionsTable.dataset.setPlacarRodadaUrlTemplate; if (!urlTemplate) return; const url = urlTemplate.replace('0', compId);
            try {
                const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') }, body: JSON.stringify({ rodada: selectedRound }) });
                if (!response.ok) throw new Error('Falha definir rodada.');
                const result = await response.json();
                if (result.status !== 'sucesso') { console.error('Erro:', result.message); } // Removido alert
            } catch (error) { console.error('Erro placar rodada:', error); alert('Erro de conexão.'); } // Mantido alert de conexão
        });
    });

    // --- Lógica Geral de Fechar Modais ---
    closeButtons.forEach(button => { button.onclick = e => { const mtc = e.target.closest('.modal'); if (mtc) closeModal(mtc); }; });
    window.onclick = event => { if (event.target && event.target.classList.contains('modal')) closeModal(event.target); };

    // --- FUNÇÃO getCookie ---
    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});