// Arquivo: static/js/telao.js
// (Substitua o seu telao.js por este)

document.addEventListener('DOMContentLoaded', function() {
    
    // --- LÓGICA DO MODO DE TEMA (ESPECÍFICA PARA O TELÃO) ---
    // (Esta parte foi mantida exatamente como estava)
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.getElementById('page-body');
    
    if(themeToggle && body) {
        const icon = themeToggle.querySelector('i');
        const enableLightMode = () => {
            body.classList.add('light-mode');
            if (icon) { icon.classList.remove('fa-sun'); icon.classList.add('fa-moon'); }
            localStorage.setItem('telao-theme', 'light');
        };
        const enableDarkMode = () => {
            body.classList.remove('light-mode');
            if (icon) { icon.classList.remove('fa-moon'); icon.classList.add('fa-sun'); }
            localStorage.setItem('telao-theme', 'dark');
        };

        if (localStorage.getItem('telao-theme') === 'light') {
            enableLightMode();
        } else {
            enableDarkMode();
        }

        themeToggle.addEventListener('click', () => {
            if (body.classList.contains('light-mode')) {
                enableDarkMode();
            } else {
                enableLightMode();
            }
        });
    }

    // --- LÓGICA DO PLACAR (MODIFICADA) ---
    // (Esta parte foi substituída para usar a API)

    // A URL agora é passada pelo template HTML (melhor prática)
    const API_URL_ELEMENT = document.getElementById('telao-api-url');
    // Esta URL é injetada no telao.html (faremos isso a seguir)
    // Por segurança, vamos definir um fallback
    const API_URL = '/api/placar/dados-atuais/';
    
    const POLLING_INTERVAL = 5000; // Busca dados a cada 5 segundos

    // Referências do DOM
    const teamAName = document.getElementById('team-a-name');
    const teamAScore = document.getElementById('team-a-score');
    const teamBName = document.getElementById('team-b-name');
    const teamBScore = document.getElementById('team-b-score');
    const versusInfo = document.getElementById('versus-info');
    const paneTitle = document.getElementById('pane-title');
    
    // Guarda os scores atuais para animar apenas quando houver mudança
    let currentScoreA = null;
    let currentScoreB = null;

    /**
     * Renderiza os dados do placar na tela.
     */
    function renderVersusScoreboard(data) {
        if (!teamAName) return; // Sai se os elementos não existirem

        const confronto = data.confronto_telao;
        
        teamAName.textContent = confronto.equipeA;
        teamBName.textContent = confronto.equipeB;
        versusInfo.textContent = `${data.modalidade} - ${data.rodada_atual}ª Rodada`;
        paneTitle.textContent = `Confronto Atual: ${data.competicao}`;

        // Anima o score apenas se ele for diferente do anterior
        if (currentScoreA !== confronto.scoreA) {
            currentScoreA = confronto.scoreA;
            teamAScore.textContent = currentScoreA;
            animateScoreUpdate(teamAScore);
        } else {
            teamAScore.textContent = currentScoreA; // Garante que está correto
        }
        
        if (currentScoreB !== confronto.scoreB) {
            currentScoreB = confronto.scoreB;
            teamBScore.textContent = currentScoreB;
            animateScoreUpdate(teamBScore);
        } else {
            teamBScore.textContent = currentScoreB; // Garante que está correto
        }
    }

    /**
     * Animação GSAP para o placar (mantida do seu código original).
     */
    function animateScoreUpdate(element) {
        gsap.fromTo(element, 
            { scale: 1.2, color: "#4ade80", textShadow: `0 0 15px #4ade80` }, 
            { scale: 1, color: 'var(--color-accent)', textShadow: 'none', duration: 0.8, ease: 'elastic.out(1, 0.5)' }
        );
    }

    /**
     * Busca os dados da API.
     */
    async function fetchPlacarData() {
        try {
            const response = await fetch(API_URL);
            
            if (!response.ok) {
                // Se a API retornar um erro (ex: 404, 500), exibe no console
                console.error('Erro ao buscar dados do placar:', response.statusText);
                paneTitle.textContent = "Erro ao conectar com o servidor.";
                return;
            }
            
            const result = await response.json();
            
            if (result.status === 'sucesso') {
                // Dados recebidos, renderiza
                renderVersusScoreboard(result.dados);
            } else {
                // Se a API retornar status: 'erro' (ex: nenhuma competição ativa)
                console.error('Erro da API:', result.message);
                paneTitle.textContent = "Nenhuma competição ativa no placar.";
                // Limpa o placar
                teamAName.textContent = "---";
                teamBName.textContent = "---";
                teamAScore.textContent = "0";
                teamBScore.textContent = "0";
                versusInfo.textContent = "Aguardando..."
            }
        } catch (error) {
            // Erro de rede (ex: servidor desligado)
            console.error('Erro de conexão:', error);
            paneTitle.textContent = "Servidor offline.";
        }
    }

    // Inicia o processo:
    fetchPlacarData(); // Busca dados imediatamente
    setInterval(fetchPlacarData, POLLING_INTERVAL); // E continua buscando a cada 5s
});