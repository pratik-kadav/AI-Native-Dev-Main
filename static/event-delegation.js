// Centralized event delegation for secure UI interactions
document.addEventListener('click', (event) => {
    const target = event.target.closest('[data-action]');
    if (!target) return;

    const action = target.dataset.action;
    const modalId = target.dataset.modalId;

    switch (action) {
        case 'open-modal':
            if (modalId && typeof openModal === 'function') {
                openModal(modalId);
            }
            break;
        case 'toggle-modal':
            if (modalId && typeof toggleModal === 'function') {
                toggleModal(modalId);
            }
            break;
        case 'close-modal':
            if (modalId && typeof closeModal === 'function') {
                closeModal(modalId);
            }
            break;
        case 'manage-appointment':
            const aptId = target.dataset.appointmentId;
            const actionType = target.dataset.actionType;
            if (aptId && actionType === 'reschedule' && typeof openRescheduleModal === 'function') {
                openRescheduleModal(aptId);
            } else if (aptId && actionType === 'cancel' && typeof openCancelModal === 'function') {
                openCancelModal(aptId);
            }
            break;
        case 'retry-connection':
            if (typeof retryConnection === 'function') {
                retryConnection();
            }
            break;
        case 'dismiss-element':
            if (target.parentElement) {
                target.parentElement.remove();
            }
            break;
        case 'toggle-error':
            const show = target.dataset.show === 'true';
            if (typeof toggleError === 'function') {
                toggleError(show);
            }
            break;
        case 'show-both':
            if (typeof showBoth === 'function') {
                showBoth();
            }
            break;
        case 'switch-view':
            const viewId = target.dataset.viewId;
            if (viewId && typeof switchView === 'function') {
                switchView(viewId);
            }
            break;
        // Additional actions can be added here
        default:
            console.warn(`No handler defined for action: ${action}`);
    }
});
