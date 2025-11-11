// Arquivo: static/js/placar.js

document.addEventListener('DOMContentLoaded', function() {
    
    // --- URLs da API ---
    const API_URL_SCRIPT_TAG = document.getElementById('api-urls');
    const API_URL_PLACAR = API_URL_SCRIPT_TAG?.dataset.apiPlacar || '/api/placar/dados-atuais/';
    const POLLING_INTERVAL = 5000; // 5 segundos

    // --- Referências do DOM ---
    const placarTitulo = document.getElementById('placar-titulo-competicao');
    const placarSubtitulo = document.getElementById('placar-subtitulo-modalidade');
    const teamAName = document.getElementById('team-a-name');
    const teamAScore = document.getElementById('team-a-score');
    const teamBName = document.getElementById('team-b-name');
    const teamBScore = document.getElementById('team-b-score');
    const versusInfo = document.getElementById('versus-info');
    const rodadaAtualDisplay = document.getElementById('rodada-atual-display');
    const rankingBody = document.getElementById('general-ranking-body');
    const votacaoContainer = document.getElementById('voting-results-container');
    const videoIframe = document.getElementById('live-video-iframe');

    // --- Lógica de Tabs ---
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabPanes = document.querySelectorAll('.tab-pane');
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetPaneId = button.dataset.target;
            
            // Ativa o botão
            tabButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');

            // Ativa o painel
            tabPanes.forEach(pane => {
                if (pane.id === targetPaneId.substring(1)) {
                    pane.classList.add('active');
                } else {
                    pane.classList.remove('active');
                }
            });
        });
    });

    // --- Lógica de carregamento de vídeo (lazy load) ---
    if (videoIframe && videoIframe.dataset.src) {
        videoIframe.src = videoIframe.dataset.src;
    }

    // --- Funções de Renderização ---

    function renderPlacarPrincipal(data) {
        placarTitulo.textContent = data.competicao || "Painel Público";
        placarSubtitulo.textContent = data.modalidade || "Acompanhe os resultados da competição em tempo real.";
        versusInfo.textContent = `Rodada ${data.rodada_atual}`;
        rodadaAtualDisplay.textContent = data.rodada_atual;

        const confronto = data.confronto_telao;
        teamAName.textContent = confronto.equipeA;
        teamAScore.textContent = confronto.scoreA;
        teamBName.textContent = confronto.equipeB;
        teamBScore.textContent = confronto.scoreB;
    }

    function renderRankingGeral(ranking) {
        if (!rankingBody) return;
        rankingBody.innerHTML = ''; // Limpa
        if (ranking.length === 0) {
            rankingBody.innerHTML = '<tr><td colspan="3" style="text-align: center;">Nenhuma pontuação registrada.</td></tr>';
            return;
        }
        ranking.forEach((equipe, index) => {
            const row = rankingBody.insertRow();
            row.innerHTML = `
                <td data-label="Pos.">${index + 1}º</td>
                <td data-label="Equipe">${equipe.nome}</td>
                <td data-label="Pontuação">${equipe.pontuacao_total}</td>
            `;
            if (index === 0) row.classList.add('rank-1');
            if (index === 1) row.classList.add('rank-2');
            if (index === 2) row.classList.add('rank-3');
        });
    }

    function renderVotacao(votos) {
        if (!votacaoContainer) return;
        votacaoContainer.innerHTML = ''; // Limpa
        if (votos.length === 0) {
            votacaoContainer.innerHTML = '<p style="text-align: center;">Nenhum voto do público registrado.</p>';
            return;
        }
        
        const totalVotos = votos.reduce((acc, equipe) => acc + equipe.votos, 0);

        votos.forEach(equipe => {
            const percent = totalVotos > 0 ? ((equipe.votos / totalVotos) * 100).toFixed(1) : 0;
            const bar = document.createElement('div');
            bar.className = 'vote-bar-container';
            bar.innerHTML = `
                <div class="vote-bar-info">
                    <span class="vote-bar-team-name">${equipe.nome}</span>
                    <span class="vote-bar-percent">${percent}%</span>
                </div>
                <div class="vote-bar-background">
                    <div class="vote-bar-fill" style="width: ${percent}%;"></div>
                </div>
            `;
            votacaoContainer.appendChild(bar);
        });
    }

    function exibirErro(message) {
        placarTitulo.textContent = "Placar Offline";
        placarSubtitulo.textContent = message;
        if (rankingBody) rankingBody.innerHTML = `<tr><td colspan="3" style="text-align: center;">${message}</td></tr>`;
        if (votacaoContainer) votacaoContainer.innerHTML = `<p style="text-align: center;">${message}</p>`;
    }

    // --- Busca de Dados ---
    async function fetchPlacarData() {
        try {
            const response = await fetch(API_URL_PLACAR);
            if (!response.ok) {
                throw new Error('Não foi possível conectar ao servidor.');
            }
            const result = await response.json();
            
            if (result.status === 'sucesso') {
                renderPlacarPrincipal(result.dados);
                renderRankingGeral(result.dados.ranking_geral);
                renderVotacao(result.dados.dados_votacao);
            } else {
                exibirErro(result.message);
            }
        } catch (error) {
            console.error('Erro ao buscar dados do placar:', error);
            exibirErro('Erro de conexão. Tentando novamente...');
        }
    }

    // Inicia
    fetchPlacarData();
    setInterval(fetchPlacarData, POLLING_INTERVAL);
});