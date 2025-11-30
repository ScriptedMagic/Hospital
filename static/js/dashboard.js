document.addEventListener('DOMContentLoaded', function() {
    initDashboard();
});

function initDashboard() {
    initSearchFilter();
    initTableSorting();
    initStatCards();
    initAppointmentCards();
    initModalHandlers();
    initDateTimePickers();
    initConfirmDialogs();
    initTooltips();
    initAutoRefresh();
    initNotifications();
}

function initSearchFilter() {
    const searchInput = document.querySelector('.search-input');
    const filterSelects = document.querySelectorAll('.filter-select');
    
    if (searchInput) {
        searchInput.addEventListener('input', debounce(function(e) {
            filterDashboardContent(e.target.value);
        }, 300));
    }
    
    filterSelects.forEach(select => {
        select.addEventListener('change', function() {
            applyFilters();
        });
    });
}

function filterDashboardContent(query) {
    const items = document.querySelectorAll('.list-item, .appointment-card, .patient-row, .doctor-row');
    
    items.forEach(item => {
        const text = item.textContent.toLowerCase();
        if (text.includes(query.toLowerCase())) {
            item.style.display = '';
        } else {
            item.style.display = 'none';
        }
    });
    
    updateEmptyState();
}

function applyFilters() {
    const statusFilter = document.querySelector('#statusFilter');
    const dateFilter = document.querySelector('#dateFilter');
    const specializationFilter = document.querySelector('#specializationFilter');
    
    const items = document.querySelectorAll('.filterable-item');
    
    items.forEach(item => {
        let show = true;
        
        if (statusFilter && statusFilter.value !== 'all') {
            if (item.dataset.status !== statusFilter.value) {
                show = false;
            }
        }
        
        if (dateFilter && dateFilter.value !== 'all') {
            if (item.dataset.date !== dateFilter.value) {
                show = false;
            }
        }
        
        if (specializationFilter && specializationFilter.value !== 'all') {
            if (item.dataset.specialization !== specializationFilter.value) {
                show = false;
            }
        }
        
        item.style.display = show ? '' : 'none';
    });
    
    updateEmptyState();
}

function initTableSorting() {
    const tableHeaders = document.querySelectorAll('.sortable-header');
    
    tableHeaders.forEach(header => {
        header.style.cursor = 'pointer';
        header.addEventListener('click', function() {
            const table = this.closest('table');
            const column = this.dataset.column;
            const currentOrder = this.dataset.order || 'asc';
            const newOrder = currentOrder === 'asc' ? 'desc' : 'asc';
            
            tableHeaders.forEach(h => {
                h.classList.remove('sorted-asc', 'sorted-desc');
                h.dataset.order = 'asc';
            });
            
            this.dataset.order = newOrder;
            this.classList.add(`sorted-${newOrder}`);
            
            sortTable(table, column, newOrder);
        });
    });
}

function sortTable(table, column, order) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    rows.sort((a, b) => {
        const aValue = a.querySelector(`[data-column="${column}"]`)?.textContent || '';
        const bValue = b.querySelector(`[data-column="${column}"]`)?.textContent || '';
        
        if (order === 'asc') {
            return aValue.localeCompare(bValue);
        } else {
            return bValue.localeCompare(aValue);
        }
    });
    
    rows.forEach(row => tbody.appendChild(row));
}

function initStatCards() {
    const statCards = document.querySelectorAll('.stat-card');
    
    statCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('fade-in');
    });
    
    animateStatNumbers();
}

function animateStatNumbers() {
    const statValues = document.querySelectorAll('.stat-card-value');
    
    statValues.forEach(stat => {
        const target = parseInt(stat.textContent);
        if (isNaN(target)) return;
        
        let current = 0;
        const increment = target / 50;
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                stat.textContent = target;
                clearInterval(timer);
            } else {
                stat.textContent = Math.floor(current);
            }
        }, 20);
    });
}

function initAppointmentCards() {
    const appointmentCards = document.querySelectorAll('.appointment-card');
    
    appointmentCards.forEach(card => {
        const actionButtons = card.querySelectorAll('.action-button');
        
        actionButtons.forEach(button => {
            button.addEventListener('click', function(e) {
                e.preventDefault();
                const action = this.dataset.action;
                const appointmentId = card.dataset.appointmentId;
                
                handleAppointmentAction(action, appointmentId);
            });
        });
    });
}

function handleAppointmentAction(action, appointmentId) {
    switch(action) {
        case 'complete':
            showCompleteAppointmentModal(appointmentId);
            break;
        case 'cancel':
            confirmCancelAppointment(appointmentId);
            break;
        case 'reschedule':
            showRescheduleModal(appointmentId);
            break;
        case 'view':
            window.location.href = `/appointment/${appointmentId}`;
            break;
    }
}

function initModalHandlers() {
    const modalTriggers = document.querySelectorAll('[data-modal-trigger]');
    
    modalTriggers.forEach(trigger => {
        trigger.addEventListener('click', function(e) {
            e.preventDefault();
            const modalId = this.dataset.modalTrigger;
            showModal(modalId);
        });
    });
    
    const modalCloses = document.querySelectorAll('.modal-close, [data-dismiss="modal"]');
    modalCloses.forEach(close => {
        close.addEventListener('click', function() {
            const modal = this.closest('.modal');
            if (modal) hideModal(modal.id);
        });
    });
    
    window.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            hideModal(e.target.id);
        }
    });
}

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'block';
        document.body.style.overflow = 'hidden';
        setTimeout(() => modal.classList.add('show'), 10);
    }
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('show');
        setTimeout(() => {
            modal.style.display = 'none';
            document.body.style.overflow = '';
        }, 300);
    }
}

function showCompleteAppointmentModal(appointmentId) {
    const modal = document.getElementById('completeAppointmentModal');
    if (modal) {
        modal.dataset.appointmentId = appointmentId;
        showModal('completeAppointmentModal');
    }
}

function showRescheduleModal(appointmentId) {
    const modal = document.getElementById('rescheduleModal');
    if (modal) {
        modal.dataset.appointmentId = appointmentId;
        showModal('rescheduleModal');
    }
}

function initDateTimePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const timeInputs = document.querySelectorAll('input[type="time"]');
    
    dateInputs.forEach(input => {
        const today = new Date().toISOString().split('T')[0];
        if (!input.hasAttribute('min')) {
            input.setAttribute('min', today);
        }
    });
    
    timeInputs.forEach(input => {
        if (!input.value) {
            const now = new Date();
            const hours = String(now.getHours()).padStart(2, '0');
            const minutes = String(Math.ceil(now.getMinutes() / 30) * 30).padStart(2, '0');
            input.value = `${hours}:${minutes}`;
        }
    });
}

function initConfirmDialogs() {
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    
    confirmButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.dataset.confirm || 'Are you sure?';
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

function confirmCancelAppointment(appointmentId) {
    if (confirm('Are you sure you want to cancel this appointment?')) {
        showLoadingSpinner();
        
        fetch(`/appointment/${appointmentId}/cancel`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            hideLoadingSpinner();
            if (data.success) {
                showNotification('Appointment cancelled successfully', 'success');
                setTimeout(() => location.reload(), 1500);
            } else {
                showNotification('Failed to cancel appointment', 'error');
            }
        })
        .catch(error => {
            hideLoadingSpinner();
            showNotification('An error occurred', 'error');
        });
    }
}

function initTooltips() {
    const tooltipTriggers = document.querySelectorAll('[data-tooltip]');
    
    tooltipTriggers.forEach(trigger => {
        trigger.addEventListener('mouseenter', function() {
            const text = this.dataset.tooltip;
            const tooltip = createTooltip(text);
            this.appendChild(tooltip);
            
            setTimeout(() => tooltip.classList.add('show'), 10);
        });
        
        trigger.addEventListener('mouseleave', function() {
            const tooltip = this.querySelector('.tooltip');
            if (tooltip) {
                tooltip.classList.remove('show');
                setTimeout(() => tooltip.remove(), 300);
            }
        });
    });
}

function createTooltip(text) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = text;
    return tooltip;
}

function initAutoRefresh() {
    const refreshInterval = 300000;
    const autoRefreshElements = document.querySelectorAll('[data-auto-refresh]');
    
    if (autoRefreshElements.length > 0) {
        setInterval(() => {
            autoRefreshElements.forEach(element => {
                refreshElement(element);
            });
        }, refreshInterval);
    }
}

function refreshElement(element) {
    const url = element.dataset.refreshUrl;
    if (!url) return;
    
    fetch(url)
        .then(response => response.text())
        .then(html => {
            element.innerHTML = html;
        })
        .catch(error => {
            console.error('Refresh failed:', error);
        });
}

function initNotifications() {
    checkNewNotifications();
    setInterval(checkNewNotifications, 60000);
}

function checkNewNotifications() {
    const notificationBell = document.querySelector('.notification-bell');
    if (!notificationBell) return;
    
    fetch('/api/notifications/unread-count')
        .then(response => response.json())
        .then(data => {
            if (data.count > 0) {
                updateNotificationBadge(data.count);
            }
        })
        .catch(error => {
            console.error('Failed to check notifications:', error);
        });
}

function updateNotificationBadge(count) {
    const badge = document.querySelector('.notification-badge');
    if (badge) {
        badge.textContent = count;
        badge.style.display = count > 0 ? 'inline-block' : 'none';
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span class="notification-message">${message}</span>
        <button class="notification-close">&times;</button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => notification.classList.add('show'), 10);
    
    notification.querySelector('.notification-close').addEventListener('click', () => {
        hideNotification(notification);
    });
    
    setTimeout(() => {
        hideNotification(notification);
    }, 5000);
}

function hideNotification(notification) {
    notification.classList.remove('show');
    setTimeout(() => notification.remove(), 300);
}

function showLoadingSpinner() {
    const spinner = document.createElement('div');
    spinner.className = 'loading-overlay';
    spinner.innerHTML = '<div class="loading-spinner"></div>';
    document.body.appendChild(spinner);
}

function hideLoadingSpinner() {
    const spinner = document.querySelector('.loading-overlay');
    if (spinner) spinner.remove();
}

function updateEmptyState() {
    const containers = document.querySelectorAll('.dashboard-content, .list-container');
    
    containers.forEach(container => {
        const visibleItems = container.querySelectorAll('.list-item:not([style*="display: none"]), .appointment-card:not([style*="display: none"])');
        const emptyState = container.querySelector('.empty-state');
        
        if (visibleItems.length === 0) {
            if (!emptyState) {
                const empty = createEmptyState();
                container.appendChild(empty);
            }
        } else {
            if (emptyState) {
                emptyState.remove();
            }
        }
    });
}

function createEmptyState() {
    const emptyState = document.createElement('div');
    emptyState.className = 'empty-state';
    emptyState.innerHTML = `
        <div class="empty-state-icon">📋</div>
        <div class="empty-state-text">No items found</div>
        <div class="empty-state-subtext">Try adjusting your filters</div>
    `;
    return emptyState;
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return date.toLocaleDateString('en-US', options);
}

function formatTime(timeString) {
    const [hours, minutes] = timeString.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

window.dashboardUtils = {
    showModal,
    hideModal,
    showNotification,
    showLoadingSpinner,
    hideLoadingSpinner,
    formatDate,
    formatTime
};