// Arquivo: static/js/voto.js

document.addEventListener('DOMContentLoaded', function() {
    gsap.registerPlugin(ScrollTrigger);

    // --- URLs da API ---
    // (Estas URLs são definidas nas rotas do Django)
    const API_URL_BUSCAR_DADOS = '/api/votacao/dados/';
    const API_URL_REGISTRAR_VOTO = '/api/votacao/registrar/';

    const disputesContainer = document.getElementById('disputes-container');

    /**
     * Busca as disputas/equipes da API e renderiza.
     */
    async function loadDisputas() {
        if (!disputesContainer) return;
        disputesContainer.innerHTML = '<p style="text-align: center; font-size: 1.2rem; color: var(--color-text-light);">Carregando disputas...</p>';

        try {
            const response = await fetch(API_URL_BUSCAR_DADOS);
            if (!response.ok) throw new Error(`Erro ${response.status} ao buscar dados.`);
            
            const result = await response.json();

            if (result.status === 'sucesso' && result.disputas.length > 0) {
                renderDisputes(result.disputas);
            } else {
                disputesContainer.innerHTML = `<p style="text-align: center; font-size: 1.2rem; color: #ffc107;">${result.message || 'Nenhuma votação ativa no momento.'}</p>`;
            }
        } catch (error) {
            console.error('Erro ao carregar disputas:', error);
            disputesContainer.innerHTML = '<p style="text-align: center; font-size: 1.2rem; color: #dc3545;">Erro de conexão. Tente recarregar a página.</p>';
        }
    }

    /**
     * Renderiza os cards de disputa na tela.
     */
    function renderDisputes(disputas) {
        if (!disputesContainer) return;
        disputesContainer.innerHTML = ''; // Limpa o "Carregando..."

        disputas.forEach(disputa => {
            const card = document.createElement('div');
            card.className = 'dispute-card';
            card.id = `disputa-${disputa.id_competicao}`;
            card.dataset.competicaoId = disputa.id_competicao;

            // Cria os botões das equipes
            const teamsHtml = disputa.equipes.map(equipe => 
                `<div class="team-option" data-team-id="${equipe.id}" data-team-name="${equipe.nome}">${equipe.nome}</div>`
            ).join('<span class="vs-separator">VS</span>'); // Adiciona 'VS' entre eles (melhoria visual)

            card.innerHTML = `
                <div class="dispute-modality">${disputa.nome_competicao}</div>
                <div class="teams-container">
                    ${teamsHtml}
                </div>
                <button class="vote-button" disabled>Selecione um time para votar</button>
            `;
            disputesContainer.appendChild(card);
        });

        // Animação de entrada dos cards
        gsap.from(".dispute-card", {
            scrollTrigger: {
                trigger: disputesContainer,
                start: 'top 85%',
                toggleActions: 'play none none none'
            },
            opacity: 0,
            stagger: 0.1,
            duration: 0.8,
            ease: 'power3.out'
        });
    }

    /**
     * Lida com os cliques dentro do container de disputas.
     */
    disputesContainer.addEventListener('click', async function(e) {
        const card = e.target.closest('.dispute-card');
        if (!card || card.classList.contains('voted')) return; // Ignora se já votou

        // Lógica para selecionar uma equipe
        if (e.target.classList.contains('team-option')) {
            const selectedTeam = e.target;
            const allOptions = card.querySelectorAll('.team-option');
            allOptions.forEach(opt => opt.classList.remove('selected'));
            selectedTeam.classList.add('selected');

            const voteButton = card.querySelector('.vote-button');
            voteButton.disabled = false;
            voteButton.textContent = `Confirmar Voto para ${selectedTeam.dataset.teamName}`;
        }

        // Lógica para clicar no botão de votar
        if (e.target.classList.contains('vote-button')) {
            const voteButton = e.target;
            const selectedOption = card.querySelector('.team-option.selected');
            
            if (selectedOption) {
                const teamId = selectedOption.dataset.teamId;
                const teamName = selectedOption.dataset.teamName;
                const competicaoId = card.dataset.competicaoId;
                
                // Desabilita o botão para evitar cliques duplos
                voteButton.disabled = true;
                voteButton.textContent = 'Enviando...';

                try {
                    // Envia o voto para a API
                    const response = await fetch(API_URL_REGISTRAR_VOTO, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            // O @csrf_exempt na view dispensa o token CSRF para esta API pública
                        },
                        body: JSON.stringify({
                            competicao_id: competicaoId,
                            equipe_id: teamId
                        })
                    });

                    const result = await response.json();
                    if (!response.ok) {
                        throw new Error(result.message || 'Erro ao registrar voto.');
                    }
                    
                    // Sucesso!
                    showSuccessAnimation(card, teamName);

                } catch (error) {
                    console.error('Erro ao enviar voto:', error.message);
                    // Reabilita o botão em caso de erro
                    voteButton.disabled = false;
                    voteButton.textContent = `Tentar novamente (Erro: ${error.message})`;
                }
            }
        }
    });

    /**
     * Exibe a animação de sucesso após o voto.
     */
    function showSuccessAnimation(card, teamName) {
        // Bloqueia o card para evitar mais interações
        card.classList.add('voted');
        
        // Cria o overlay de sucesso
        const successOverlay = document.createElement('div');
        successOverlay.className = 'vote-success-overlay';
        successOverlay.innerHTML = `
            <div class="icon"><i class="fa-solid fa-circle-check"></i></div>
            <p class="message">Voto para ${teamName} registrado!</p>
        `;
        card.appendChild(successOverlay);
        
        // Animação de confirmação
        const tl = gsap.timeline();
        tl.to([card.querySelectorAll('.teams-container, .dispute-modality, .vote-button')], { opacity: 0, duration: 0.3, ease: 'power2.in' })
          .to(successOverlay, { opacity: 1, visibility: 'visible', duration: 0.5, ease: 'power2.out' })
          .fromTo(successOverlay.querySelector('.icon'), 
            { scale: 0.5 }, 
            { scale: 1, duration: 0.8, ease: 'elastic.out(1, 0.5)' }, 
            "-=0.3"
          );
    }

    // Renderização inicial
    loadDisputas();
});