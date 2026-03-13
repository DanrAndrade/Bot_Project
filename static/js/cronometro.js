/**
 * Cronômetro Integrado (RF-013)
 * Sincroniza com o backend via API
 */

let partidaId = null;
let intervaloAtualizacao = null;

class Cronometro {
    constructor(partidaId, duracaoTotal = 180) {
        this.partidaId = partidaId;
        this.duracaoTotal = duracaoTotal;
        this.tempoRestante = duracaoTotal;
        this.emExecucao = false;
    }

    async iniciar() {
        try {
            const response = await fetch(`/api/mobile/partidas/${this.partidaId}/iniciar_cronometro/`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                this.emExecucao = true;
                this.iniciarAtualizacao();
                console.log('Cronômetro iniciado');
            } else {
                const error = await response.json();
                alert(error.error || 'Erro ao iniciar cronômetro');
            }
        } catch (error) {
            console.error('Erro:', error);
            alert('Erro ao iniciar cronômetro');
        }
    }

    async pausar() {
        try {
            const response = await fetch(`/api/mobile/partidas/${this.partidaId}/pausar_cronometro/`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                this.emExecucao = false;
                this.pararAtualizacao();
                const data = await response.json();
                console.log('Cronômetro pausado:', data.tempo_acumulado);
            } else {
                const error = await response.json();
                alert(error.error || 'Erro ao pausar cronômetro');
            }
        } catch (error) {
            console.error('Erro:', error);
            alert('Erro ao pausar cronômetro');
        }
    }

    async resetar() {
        try {
            const response = await fetch(`/api/mobile/partidas/${this.partidaId}/resetar_cronometro/`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`,
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                this.emExecucao = false;
                this.pararAtualizacao();
                this.atualizarDisplay(0);
                console.log('Cronômetro resetado');
            }
        } catch (error) {
            console.error('Erro:', error);
            alert('Erro ao resetar cronômetro');
        }
    }

    async obterStatus() {
        try {
            const response = await fetch(`/api/mobile/partidas/${this.partidaId}/status_cronometro/`, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                }
            });

            if (response.ok) {
                const data = await response.json();
                this.atualizarDisplay(data.tempo_restante);
                return data;
            }
        } catch (error) {
            console.error('Erro ao obter status:', error);
        }
    }

    iniciarAtualizacao() {
        this.pararAtualizacao();
        intervaloAtualizacao = setInterval(() => {
            this.obterStatus();
        }, 1000); // Atualizar a cada segundo
    }

    pararAtualizacao() {
        if (intervaloAtualizacao) {
            clearInterval(intervaloAtualizacao);
            intervaloAtualizacao = null;
        }
    }

    atualizarDisplay(segundos) {
        const minutos = Math.floor(segundos / 60);
        const segs = segundos % 60;
        const display = `${String(minutos).padStart(2, '0')}:${String(segs).padStart(2, '0')}`;

        const elemento = document.getElementById('cronometroDisplay');
        if (elemento) {
            elemento.textContent = display;

            // Mudar cor se tempo acabando
            if (segundos < 30) {
                elemento.style.color = '#ef4444';
            } else {
                elemento.style.color = 'white';
            }
        }
    }
}

// Instância global
let cronometro = null;

function inicializarCronometro(partidaIdParam) {
    partidaId = partidaIdParam;
    cronometro = new Cronometro(partidaId);
    cronometro.obterStatus(); // Carregar status inicial
}

function iniciarCronometro() {
    if (cronometro) {
        cronometro.iniciar();
    }
}

function pausarCronometro() {
    if (cronometro) {
        cronometro.pausar();
    }
}

function resetarCronometro() {
    if (cronometro) {
        if (confirm('Tem certeza que deseja resetar o cronômetro?')) {
            cronometro.resetar();
        }
    }
}
