/**
 * Súmula Digital (RF-012)
 * Gerencia pontuação e validação da súmula
 */

let sumulaId = null;
let partidaAtual = null;

async function carregarSumula(partidaIdParam) {
    partidaId = partidaIdParam;

    try {
        // Buscar ou criar súmula
        const response = await fetch(`/api/mobile/sumulas/?partida=${partidaId}`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            if (data.results && data.results.length > 0) {
                sumulaId = data.results[0].id;
                carregarDadosSumula(data.results[0]);
            } else {
                // Criar nova súmula
                await criarSumula(partidaId);
            }
        }
    } catch (error) {
        console.error('Erro ao carregar súmula:', error);
    }
}

async function criarSumula(partidaId) {
    try {
        const response = await fetch('/api/mobile/sumulas/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                partida: partidaId,
                status: 'em_andamento'
            })
        });

        if (response.ok) {
            const data = await response.json();
            sumulaId = data.id;
            console.log('Súmula criada:', sumulaId);
        }
    } catch (error) {
        console.error('Erro ao criar súmula:', error);
    }
}

function carregarDadosSumula(sumula) {
    // Verificar se está validada
    if (sumula.status === 'validada') {
        document.getElementById('btnValidar').disabled = true;
        document.getElementById('btnValidar').textContent = 'Súmula Validada (Imutável)';
        alert('Esta súmula já foi validada e não pode ser editada (RN-007)');
    }

    // Carregar histórico
    carregarHistorico();
}

async function adicionarPontuacao(equipeId, criterioId, valor) {
    if (!sumulaId) {
        alert('Súmula não inicializada');
        return;
    }

    try {
        const response = await fetch(`/api/mobile/sumulas/${sumulaId}/adicionar_item/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                equipe: equipeId,
                criterio: criterioId,
                valor: valor
            })
        });

        if (response.ok) {
            console.log('Pontuação adicionada');
            carregarHistorico();
        } else {
            const error = await response.json();
            alert(error.error || 'Erro ao adicionar pontuação');
        }
    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao adicionar pontuação');
    }
}

async function carregarHistorico() {
    if (!sumulaId) return;

    try {
        const response = await fetch(`/api/mobile/sumulas/${sumulaId}/itens/`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (response.ok) {
            const itens = await response.json();
            exibirHistorico(itens);
        }
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
    }
}

function exibirHistorico(itens) {
    const lista = document.getElementById('historicoLista');
    if (!lista) return;

    if (itens.length === 0) {
        lista.innerHTML = '<p>Nenhum evento registrado ainda.</p>';
        return;
    }

    lista.innerHTML = itens.map(item => `
        <div class="historico-item">
            <strong>${item.equipe_nome}</strong> - ${item.criterio_nome}: 
            <span style="color: #3b82f6; font-weight: bold;">${item.valor} pontos</span>
            <br>
            <small>${new Date(item.timestamp).toLocaleString('pt-BR')}</small>
        </div>
    `).join('');
}

async function validarSumula() {
    if (!sumulaId) {
        alert('Súmula não inicializada');
        return;
    }

    if (!confirm('Tem certeza que deseja validar a súmula? Após validação ela não poderá ser editada (RN-007).')) {
        return;
    }

    try {
        const response = await fetch(`/api/mobile/sumulas/${sumulaId}/validar/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json'
            }
        });

        if (response.ok) {
            alert('Súmula validada com sucesso!');
            document.getElementById('btnValidar').disabled = true;
            document.getElementById('btnValidar').textContent = 'Súmula Validada (Imutável)';
        } else {
            const error = await response.json();
            alert(error.error || 'Erro ao validar súmula');
        }
    } catch (error) {
        console.error('Erro:', error);
        alert('Erro ao validar súmula');
    }
}

// Inicializar quando a página carregar
document.addEventListener('DOMContentLoaded', function () {
    // Obter partidaId da URL ou de algum lugar
    const urlParams = new URLSearchParams(window.location.search);
    const partidaIdFromUrl = urlParams.get('partida');

    if (partidaIdFromUrl) {
        carregarSumula(partidaIdFromUrl);
        inicializarCronometro(partidaIdFromUrl);
    }
});
