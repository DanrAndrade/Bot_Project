document.addEventListener('DOMContentLoaded', function () {
    // --- Referências Globais ---
    const instTable = document.getElementById('inst-table');
    const instModal = document.getElementById('inst-modal');
    const deleteConfirmModal = document.getElementById('delete-confirm-modal');
    const closeButtons = document.querySelectorAll('.modal .close-button');

    // --- Modal de Criação/Edição ---
    const openCreateInstModalBtn = document.getElementById('open-create-inst-modal');
    const instForm = document.getElementById('inst-form');
    const instIdInput = document.getElementById('inst-id');
    const instModalTitle = document.getElementById('inst-modal-title');
    const instNameInput = document.getElementById('inst-name');
    const instTypeSelect = document.getElementById('inst-type');
    const instAddressInput = document.getElementById('inst-address');

    // --- Modal de Deletar ---
    const deleteInstForm = document.getElementById('delete-inst-form');
    const instToDeleteNameSpan = document.getElementById('inst-to-delete-name');
    const cancelDeleteInstBtn = document.getElementById('cancel-delete-inst');

    // --- Funções de utilidade ---
    function openModal(modal) { if (!modal) return; modal.style.display = 'flex'; const mc = modal.querySelector('.modal-content'); if (mc) gsap.fromTo(mc, { opacity: 0, y: -50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.7)' }); }
    function closeModal(modal) { if (!modal) return; const mc = modal.querySelector('.modal-content'); if (mc) gsap.to(mc, { opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: 'power2.in', onComplete: () => { modal.style.display = 'none'; } }); }

    // --- Abrir Modal Criação ---
    if (openCreateInstModalBtn) {
        openCreateInstModalBtn.onclick = () => {
            if (!instForm) return; instForm.reset();
            if (instIdInput) instIdInput.value = '';
            if (instModalTitle) instModalTitle.textContent = 'Cadastrar Nova Instituição';
            if (instForm.dataset.createUrl) { instForm.action = instForm.dataset.createUrl; }
            openModal(instModal);
        };
    }

    // --- Abrir Modal Edição ---
    document.querySelectorAll('.edit-inst-button').forEach(button => {
        button.addEventListener('click', async (e) => {
            const instId = e.currentTarget.dataset.id; if (!instTable) return;
            const detailsUrlTemplate = instTable.dataset.detailsUrlTemplate;
            const editUrlTemplate = instTable.dataset.editUrlTemplate;

            const detailsUrl = detailsUrlTemplate.replace('0', instId);
            const editUrl = editUrlTemplate.replace('0', instId);

            try {
                const response = await fetch(detailsUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') } });
                const result = await response.json();
                if (result.status === 'sucesso') {
                    const inst = result.instituicao;
                    if (instIdInput) instIdInput.value = inst.id;
                    if (instModalTitle) instModalTitle.textContent = `Editar: ${inst.nome}`;
                    if (instNameInput) instNameInput.value = inst.nome;
                    if (instTypeSelect) instTypeSelect.value = inst.tipo;
                    if (instAddressInput) instAddressInput.value = inst.endereco || '';
                    instForm.action = editUrl;
                    openModal(instModal);
                }
            } catch (error) { console.error('Erro:', error); alert('Erro ao carregar dados.'); }
        });
    });

    // --- Abrir Modal Delete ---
    document.querySelectorAll('.delete-inst-button').forEach(button => {
        button.addEventListener('click', e => {
            const instId = e.currentTarget.dataset.id;
            const row = button.closest('tr');
            if (!row) return;
            const nameCell = row.querySelector('td[data-label="Nome"]');
            const name = nameCell ? nameCell.textContent.trim() : 'Instituição';

            const urlTemplate = instTable.dataset.deleteUrlTemplate;
            const deleteUrl = urlTemplate.replace('0', instId);

            if (instToDeleteNameSpan) instToDeleteNameSpan.textContent = name;
            if (deleteInstForm) deleteInstForm.action = deleteUrl;
            openModal(deleteConfirmModal);
        });
    });

    if (cancelDeleteInstBtn) cancelDeleteInstBtn.onclick = () => closeModal(deleteConfirmModal);

    closeButtons.forEach(button => { button.onclick = e => { const mtc = e.target.closest('.modal'); if (mtc) closeModal(mtc); }; });
    window.onclick = event => { if (event.target && event.target.classList.contains('modal')) closeModal(event.target); };

    function getCookie(name) { let cookieValue = null; if (document.cookie && document.cookie !== '') { const cookies = document.cookie.split(';'); for (let i = 0; i < cookies.length; i++) { const cookie = cookies[i].trim(); if (cookie.substring(0, name.length + 1) === (name + '=')) { cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); break; } } } return cookieValue; }
});
