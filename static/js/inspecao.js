document.addEventListener('DOMContentLoaded', function () {
    const filterSelect = document.getElementById('comp-filter');
    const tableRows = document.querySelectorAll('#inspecao-table-body tr');
    const modal = document.getElementById('inspecao-modal');
    const closeButtons = document.querySelectorAll('.close-button');
    const table = document.getElementById('inspecao-table');

    // Form fields
    const compIdInput = document.getElementById('insp-comp-id');
    const equipeIdInput = document.getElementById('insp-equipe-id');
    const weightInput = document.getElementById('insp-weight');
    const dimCheckbox = document.getElementById('insp-dimensoes');
    const obsInput = document.getElementById('insp-obs');

    const btnAprovar = document.getElementById('btn-aprovar');
    const btnReprovar = document.getElementById('btn-reprovar');

    // Filtering
    filterSelect.addEventListener('change', (e) => {
        const selectedComp = e.target.value;
        tableRows.forEach(row => {
            if (selectedComp === 'all' || row.dataset.compId === selectedComp) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    });

    // Opening Modal
    document.querySelectorAll('.inspect-button').forEach(btn => {
        btn.addEventListener('click', () => {
            const data = btn.dataset;
            compIdInput.value = data.compId;
            equipeIdInput.value = data.equipeId;
            weightInput.value = data.weight;
            dimCheckbox.checked = data.dim === 'true';
            obsInput.value = data.obs;

            // Set Modal State
            modal.style.display = 'flex';
            gsap.fromTo(modal.querySelector('.modal-content'),
                { opacity: 0, scale: 0.9 },
                { opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(1.7)' }
            );
        });
    });

    // Actions
    async function submitInspection(status) {
        const payload = {
            competicao_id: compIdInput.value,
            equipe_id: equipeIdInput.value,
            peso: weightInput.value,
            dimensoes_ok: dimCheckbox.checked,
            status: status,
            obs: obsInput.value
        };

        try {
            const response = await fetch(table.dataset.apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify(payload)
            });

            const result = await response.json();
            if (result.status === 'sucesso') {
                // Fechar modal e recarregar
                modal.style.display = 'none';
                location.reload();
            } else {
                alert('Erro: ' + result.message);
            }
        } catch (error) {
            console.error(error);
            alert('Erro de conexão.');
        }
    }

    if (btnAprovar) btnAprovar.onclick = () => submitInspection('aprovado');
    if (btnReprovar) btnReprovar.onclick = () => submitInspection('reprovado');

    // Utilities
    closeButtons.forEach(btn => btn.onclick = () => modal.style.display = 'none');
    window.onclick = (e) => { if (e.target === modal) modal.style.display = 'none'; };

    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});
