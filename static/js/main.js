document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initFlashMessages();
    initFormValidation();
    initPasswordToggles();
    initConfirmationDialogs();
    initSearchFunctionality();
    initTableSorting();
    initModals();
    initDatePickerRestrictions();
    initTimeSlotSelection();
    initMobileMenu();
    initSmoothScrolling();
    initFormSubmission();
    initCopyToClipboard();
    initCharacterCounters();
    initNotificationSystem();
    
    console.log('Hospital Management System initialized.');
});


// 🔶 FLASH MESSAGE AUTO-DISMISS
function initFlashMessages() {
    const flashMessages = document.querySelectorAll('.alert:not(.alert-permanent)');
    
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.transition = 'opacity 0.5s ease-out';
            message.style.opacity = '0';
            
            setTimeout(() => {
                message.remove();
            }, 500);
        }, 5000);
    });
    
    // Manual close button
    document.querySelectorAll('.alert .close').forEach(button => {
        button.addEventListener('click', function() {
            const alert = this.closest('.alert');
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        });
    });
}


// 🔶 FORM VALIDATION
function initFormValidation() {
    const forms = document.querySelectorAll('form[data-validate="true"]');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                if (this.classList.contains('is-invalid')) {
                    validateField(this);
                }
            });
        });
        
        form.addEventListener('submit', function(e) {
            let isValid = true;
            
            inputs.forEach(input => {
                if (!validateField(input)) {
                    isValid = false;
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                showNotification('Please fix all errors before submitting', 'error', 3000);
            }
        });
    });
}

function validateField(field) {
    const value = field.value.trim();
    const type = field.getAttribute('data-validate-type') || field.type;
    let isValid = true;
    let errorMessage = '';
    
    // Skip validation if field is not required and empty
    if (!field.hasAttribute('required') && value === '') {
        removeError(field);
        return true;
    }
    
    // Required field check
    if (field.hasAttribute('required') && value === '') {
        isValid = false;
        errorMessage = 'This field is required';
    }
    // Email validation
    else if (type === 'email' && !validateEmail(value)) {
        isValid = false;
        errorMessage = 'Please enter a valid email address';
    }
    // Phone validation
    else if (type === 'tel' || field.name === 'phone') {
        if (!validatePhone(value)) {
            isValid = false;
            errorMessage = 'Please enter a valid 10-digit phone number';
        }
    }
    // Password validation
    else if (type === 'password' && field.name !== 'confirm_password') {
        if (!validatePassword(value)) {
            isValid = false;
            errorMessage = 'Password must be at least 6 characters with a letter and number';
        }
    }
    // Password confirmation
    else if (field.name === 'confirm_password') {
        const password = document.querySelector('input[name="password"]');
        if (password && !validatePasswordMatch(password.value, value)) {
            isValid = false;
            errorMessage = 'Passwords do not match';
        }
    }
    // Date validation (must be today or future)
    else if (type === 'date' && field.hasAttribute('data-future-only')) {
        if (!validateDate(value)) {
            isValid = false;
            errorMessage = 'Please select today or a future date';
        }
    }
    // Min length validation
    else if (field.hasAttribute('minlength')) {
        const minLength = parseInt(field.getAttribute('minlength'));
        if (value.length < minLength) {
            isValid = false;
            errorMessage = `Minimum ${minLength} characters required`;
        }
    }
    
    if (isValid) {
        removeError(field);
    } else {
        showError(field, errorMessage);
    }
    
    return isValid;
}

function validateEmail(email) {
    const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return pattern.test(email);
}

function validatePhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return cleaned.length === 10;
}

function validatePassword(password) {
    if (password.length < 6) return false;
    
    const hasLetter = /[a-zA-Z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    
    return hasLetter && hasNumber;
}

function validatePasswordMatch(pass1, pass2) {
    return pass1 === pass2;
}

function validateDate(dateString) {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const selectedDate = new Date(dateString);
    
    return selectedDate >= today;
}

function validateTimeRange(startTime, endTime) {
    return endTime > startTime;
}

function showError(field, message) {
    field.classList.add('is-invalid');
    field.classList.remove('is-valid');
    
    let errorDiv = field.nextElementSibling;
    if (!errorDiv || !errorDiv.classList.contains('invalid-feedback')) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        field.parentNode.insertBefore(errorDiv, field.nextSibling);
    }
    
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

function removeError(field) {
    field.classList.remove('is-invalid');
    field.classList.add('is-valid');
    
    const errorDiv = field.nextElementSibling;
    if (errorDiv && errorDiv.classList.contains('invalid-feedback')) {
        errorDiv.style.display = 'none';
    }
}


// 🔶 PASSWORD TOGGLE
function initPasswordToggles() {
    const toggleButtons = document.querySelectorAll('[data-toggle="password"]');
    
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            const input = document.getElementById(targetId);
            const icon = this.querySelector('i');
            
            if (input) {
                togglePasswordVisibility(input, icon);
            }
        });
    });
}

function togglePasswordVisibility(input, icon) {
    if (input.type === 'password') {
        input.type = 'text';
        if (icon) {
            icon.classList.remove('fa-eye');
            icon.classList.add('fa-eye-slash');
        }
    } else {
        input.type = 'password';
        if (icon) {
            icon.classList.remove('fa-eye-slash');
            icon.classList.add('fa-eye');
        }
    }
}


// 🔶 CONFIRMATION DIALOGS
function initConfirmationDialogs() {
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    
    confirmButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm');
            
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}


// 🔶 SEARCH FUNCTIONALITY
function initSearchFunctionality() {
    const searchInputs = document.querySelectorAll('[data-search-target]');
    
    searchInputs.forEach(input => {
        const targetId = input.getAttribute('data-search-target');
        const target = document.getElementById(targetId);
        
        if (target) {
            input.addEventListener('input', debounce(function() {
                performSearch(this.value, target);
            }, 300));
        }
    });
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func.apply(this, args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function performSearch(query, target) {
    const searchQuery = query.toLowerCase().trim();
    const items = target.querySelectorAll('[data-searchable]');
    let visibleCount = 0;
    
    items.forEach(item => {
        const text = item.textContent.toLowerCase();
        
        if (text.includes(searchQuery)) {
            item.style.display = '';
            visibleCount++;
        } else {
            item.style.display = 'none';
        }
    });
    
    // Show "No results" message
    let noResultsMsg = target.querySelector('.no-results-message');
    
    if (visibleCount === 0) {
        if (!noResultsMsg) {
            noResultsMsg = document.createElement('div');
            noResultsMsg.className = 'no-results-message alert alert-info';
            noResultsMsg.textContent = 'No results found';
            target.appendChild(noResultsMsg);
        }
        noResultsMsg.style.display = 'block';
    } else if (noResultsMsg) {
        noResultsMsg.style.display = 'none';
    }
}


// 🔶 TABLE SORTING
function initTableSorting() {
    const sortableHeaders = document.querySelectorAll('th[data-sort]');
    
    sortableHeaders.forEach(header => {
        header.style.cursor = 'pointer';
        header.addEventListener('click', function() {
            const table = this.closest('table');
            const columnIndex = Array.from(this.parentElement.children).indexOf(this);
            const currentOrder = this.getAttribute('data-order') || 'asc';
            const newOrder = currentOrder === 'asc' ? 'desc' : 'asc';
            
            sortTable(columnIndex, table, newOrder);
            
            // Update sort indicators
            sortableHeaders.forEach(h => {
                h.removeAttribute('data-order');
                const icon = h.querySelector('.sort-icon');
                if (icon) icon.remove();
            });
            
            this.setAttribute('data-order', newOrder);
            const icon = document.createElement('i');
            icon.className = `fas fa-sort-${newOrder === 'asc' ? 'up' : 'down'} sort-icon ms-1`;
            this.appendChild(icon);
        });
    });
}

function sortTable(columnIndex, table, order) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    const sortedRows = rows.sort((a, b) => {
        const aCell = a.cells[columnIndex].textContent.trim();
        const bCell = b.cells[columnIndex].textContent.trim();
        
        // Check if numeric
        const aNum = parseFloat(aCell);
        const bNum = parseFloat(bCell);
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return order === 'asc' ? aNum - bNum : bNum - aNum;
        }
        
        // Check if date
        const aDate = new Date(aCell);
        const bDate = new Date(bCell);
        
        if (!isNaN(aDate) && !isNaN(bDate)) {
            return order === 'asc' ? aDate - bDate : bDate - aDate;
        }
        
        // String comparison
        return order === 'asc' 
            ? aCell.localeCompare(bCell) 
            : bCell.localeCompare(aCell);
    });
    
    // Clear and re-append sorted rows
    tbody.innerHTML = '';
    sortedRows.forEach(row => tbody.appendChild(row));
}


// 🔶 MODAL FUNCTIONALITY
function initModals() {
    // Open modal buttons
    document.querySelectorAll('[data-modal-open]').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const modalId = this.getAttribute('data-modal-open');
            openModal(modalId);
        });
    });
    
    // Close modal buttons
    document.querySelectorAll('[data-modal-close]').forEach(button => {
        button.addEventListener('click', function() {
            const modal = this.closest('.modal');
            if (modal) closeModal(modal.id);
        });
    });
    
    // Close on outside click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', function(e) {
            if (e.target === this) {
                closeModal(this.id);
            }
        });
    });
    
    // Close on ESC key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const openModal = document.querySelector('.modal.show');
            if (openModal) closeModal(openModal.id);
        }
    });
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('show');
        modal.style.display = 'block';
        document.body.style.overflow = 'hidden';
        
        // Fade in animation
        setTimeout(() => {
            modal.style.opacity = '1';
        }, 10);
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.opacity = '0';
        
        setTimeout(() => {
            modal.classList.remove('show');
            modal.style.display = 'none';
            document.body.style.overflow = '';
        }, 300);
    }
}


// 🔶 DATE PICKER RESTRICTIONS
function initDatePickerRestrictions() {
    const datePickers = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    datePickers.forEach(picker => {
        // Set min date to today for future-only dates
        if (picker.hasAttribute('data-future-only')) {
            picker.setAttribute('min', today);
        }
        
        // Set max date (e.g., +7 days for appointments)
        if (picker.hasAttribute('data-max-days')) {
            const maxDays = parseInt(picker.getAttribute('data-max-days'));
            const maxDate = new Date();
            maxDate.setDate(maxDate.getDate() + maxDays);
            picker.setAttribute('max', maxDate.toISOString().split('T')[0]);
        }
    });
}


// 🔶 TIME SLOT SELECTION
function initTimeSlotSelection() {
    const dateInput = document.getElementById('appointment_date');
    const doctorInput = document.getElementById('doctor_id');
    const timeSlotsContainer = document.getElementById('time-slots-container');
    
    if (dateInput && doctorInput && timeSlotsContainer) {
        const loadSlots = () => {
            const doctorId = doctorInput.value;
            const date = dateInput.value;
            
            if (doctorId && date) {
                loadTimeSlots(doctorId, date, timeSlotsContainer);
            }
        };
        
        dateInput.addEventListener('change', loadSlots);
        doctorInput.addEventListener('change', loadSlots);
    }
}

function loadTimeSlots(doctorId, date, container) {
    container.innerHTML = '<div class="text-center"><i class="fas fa-spinner fa-spin"></i> Loading slots...</div>';
    
    // AJAX call to get available slots (adjust URL as needed)
    fetch(`/api/available-slots?doctor_id=${doctorId}&date=${date}`)
        .then(response => response.json())
        .then(data => {
            displayTimeSlots(data.slots, container);
        })
        .catch(error => {
            console.error('Error loading time slots:', error);
            container.innerHTML = '<div class="alert alert-warning">Unable to load time slots. Please try again.</div>';
        });
}

function displayTimeSlots(slots, container) {
    if (!slots || slots.length === 0) {
        container.innerHTML = '<div class="alert alert-info">No available slots for this date.</div>';
        return;
    }
    
    container.innerHTML = '<div class="row g-2"></div>';
    const row = container.querySelector('.row');
    
    slots.forEach(slot => {
        const col = document.createElement('div');
        col.className = 'col-4 col-md-3';
        
        const button = document.createElement('button');
        button.type = 'button';
        button.className = `btn btn-outline-primary btn-sm w-100 time-slot-btn ${slot.available ? '' : 'disabled'}`;
        button.textContent = slot.time;
        button.disabled = !slot.available;
        
        if (slot.available) {
            button.addEventListener('click', function() {
                selectTimeSlot(slot.time, container);
            });
        }
        
        col.appendChild(button);
        row.appendChild(col);
    });
}

function selectTimeSlot(time, container) {
    // Remove previous selection
    container.querySelectorAll('.time-slot-btn').forEach(btn => {
        btn.classList.remove('active', 'btn-primary');
        btn.classList.add('btn-outline-primary');
    });
    
    // Mark selected slot
    event.target.classList.remove('btn-outline-primary');
    event.target.classList.add('active', 'btn-primary');
    
    // Update hidden input
    const timeInput = document.getElementById('appointment_time');
    if (timeInput) {
        timeInput.value = time;
    }
}


// 🔶 NAVBAR MOBILE MENU
function initMobileMenu() {
    const hamburger = document.querySelector('.hamburger-menu');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (hamburger && mobileMenu) {
        hamburger.addEventListener('click', toggleMobileMenu);
        
        // Close when clicking outside
        document.addEventListener('click', function(e) {
            if (!mobileMenu.contains(e.target) && !hamburger.contains(e.target)) {
                mobileMenu.classList.remove('active');
            }
        });
        
        // Close when clicking menu item
        mobileMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', function() {
                mobileMenu.classList.remove('active');
            });
        });
    }
}

function toggleMobileMenu() {
    const mobileMenu = document.querySelector('.mobile-menu');
    if (mobileMenu) {
        mobileMenu.classList.toggle('active');
    }
}


// 🔶 SMOOTH SCROLLING
function initSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            if (href !== '#' && href !== '#!') {
                e.preventDefault();
                const target = document.querySelector(href);
                
                if (target) {
                    smoothScroll(target);
                }
            }
        });
    });
}

function smoothScroll(target) {
    const headerOffset = 80; // Adjust based on your fixed header height
    const elementPosition = target.getBoundingClientRect().top;
    const offsetPosition = elementPosition + window.pageYOffset - headerOffset;
    
    window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
    });
}


// 🔶 FORM SUBMISSION HANDLING
function initFormSubmission() {
    const forms = document.querySelectorAll('form[data-ajax-submit]');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = this.querySelector('[type="submit"]');
            
            if (submitBtn && !submitBtn.disabled) {
                // Show loading state
                const originalText = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                
                // Re-enable after a delay (in case of client-side error)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 5000);
            }
        });
    });
}


// 🔶 COPY TO CLIPBOARD
function initCopyToClipboard() {
    document.querySelectorAll('[data-copy]').forEach(button => {
        button.addEventListener('click', function() {
            const text = this.getAttribute('data-copy');
            copyToClipboard(text, this);
        });
    });
}

function copyToClipboard(text, button) {
    navigator.clipboard.writeText(text).then(() => {
        // Show tooltip
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check"></i> Copied!';
        button.classList.add('btn-success');
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.classList.remove('btn-success');
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy:', err);
        showNotification('Failed to copy to clipboard', 'error', 3000);
    });
}


// 🔶 PRINT FUNCTIONALITY
function printElement(elementId) {
    const element = document.getElementById(elementId);
    
    if (element) {
        const printWindow = window.open('', '', 'height=600,width=800');
        printWindow.document.write('<html><head><title>Print</title>');
        
        // Copy stylesheets
        document.querySelectorAll('link[rel="stylesheet"]').forEach(link => {
            printWindow.document.write(`<link rel="stylesheet" href="${link.href}">`);
        });
        
        printWindow.document.write('</head><body>');
        printWindow.document.write(element.innerHTML);
        printWindow.document.write('</body></html>');
        
        printWindow.document.close();
        printWindow.focus();
        
        setTimeout(() => {
            printWindow.print();
            printWindow.close();
        }, 250);
    }
}


// 🔶 CHARACTER COUNTER
function initCharacterCounters() {
    document.querySelectorAll('[data-char-counter]').forEach(textarea => {
        const maxLength = textarea.getAttribute('maxlength') || 500;
        setupCharCounter(textarea, maxLength);
    });
}

function setupCharCounter(textarea, maxLength) {
    // Create counter element
    const counter = document.createElement('div');
    counter.className = 'char-counter text-muted small mt-1';
    textarea.parentNode.insertBefore(counter, textarea.nextSibling);
    
    const updateCounter = () => {
        const remaining = maxLength - textarea.value.length;
        counter.textContent = `${remaining} characters remaining`;
        
        if (remaining < 20) {
            counter.classList.add('text-danger');
            counter.classList.remove('text-muted');
        } else {
            counter.classList.add('text-muted');
            counter.classList.remove('text-danger');
        }
    };
    
    textarea.addEventListener('input', updateCounter);
    updateCounter(); // Initial count
}


// 🔶 DYNAMIC FORM FIELDS
function addFormField(containerId, fieldTemplate) {
    const container = document.getElementById(containerId);
    
    if (container) {
        const newField = document.createElement('div');
        newField.className = 'dynamic-field-group';
        newField.innerHTML = fieldTemplate;
        
        // Add remove button
        const removeBtn = document.createElement('button');
        removeBtn.type = 'button';
        removeBtn.className = 'btn btn-sm btn-danger remove-field';
        removeBtn.innerHTML = '<i class="fas fa-times"></i>';
        removeBtn.addEventListener('click', function() {
            newField.remove();
        });
        
        newField.appendChild(removeBtn);
        container.appendChild(newField);
    }
}


// 🔶 AJAX HELPERS
function ajaxRequest(url, method = 'GET', data = null, successCallback = null, errorCallback = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        }
    };
    
    // Add CSRF token if available
    const csrfToken = document.querySelector('meta[name="csrf-token"]');
    if (csrfToken) {
        options.headers['X-CSRFToken'] = csrfToken.getAttribute('content');
    }
    
    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }
    
    fetch(url, options)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (successCallback) successCallback(data);
        })
        .catch(error => {
            console.error('AJAX Error:', error);
            if (errorCallback) {
                errorCallback(error);
            } else {
                showNotification('An error occurred. Please try again.', 'error', 3000);
            }
        });
}


// 🔶 NOTIFICATION SYSTEM
function initNotificationSystem() {
    // Create notification container if it doesn't exist
    if (!document.getElementById('notification-container')) {
        const container = document.createElement('div');
        container.id = 'notification-container';
        container.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 9999;';
        document.body.appendChild(container);
    }
}

function showNotification(message, type = 'info', duration = 3000) {
    const container = document.getElementById('notification-container');
    
    if (!container) return;
    
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show notification-toast`;
    notification.style.cssText = 'min-width: 300px; margin-bottom: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    container.appendChild(notification);
    
    // Auto dismiss
    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, duration);
    
    // Manual close
    notification.querySelector('.btn-close').addEventListener('click', () => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    });
}


// 🔶 UTILITY FUNCTIONS
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    const date = new Date(dateString);
    return date.toLocaleDateString(undefined, options);
}

function formatTime(timeString) {
    const [hours, minutes] = timeString.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

function capitalizeFirstLetter(string) {
    return string.charAt(0).toUpperCase() + string.slice(1);
}

function truncateText(text, length = 100) {
    if (text.length <= length) return text;
    return text.substring(0, length) + '...';
}


// 🔶 AUTO-COMPLETE SEARCH (BONUS)
function setupAutocomplete(inputId, dataSource) {
    const input = document.getElementById(inputId);
    
    if (!input) return;
    
    const resultsDiv = document.createElement('div');
    resultsDiv.className = 'autocomplete-results';
    resultsDiv.style.cssText = 'position: absolute; background: white; border: 1px solid #ddd; max-height: 200px; overflow-y: auto; z-index: 1000; display: none;';
    input.parentNode.style.position = 'relative';
    input.parentNode.appendChild(resultsDiv);
    
    input.addEventListener('input', debounce(function() {
        const query = this.value.toLowerCase();
        
        if (query.length < 2) {
            resultsDiv.style.display = 'none';
            return;
        }
        
        const matches = dataSource.filter(item => 
            item.toLowerCase().includes(query)
        );
        
        if (matches.length > 0) {
            resultsDiv.innerHTML = matches.map(item => 
                `<div class="autocomplete-item p-2" style="cursor: pointer;">${item}</div>`
            ).join('');
            
            resultsDiv.style.display = 'block';
            
            resultsDiv.querySelectorAll('.autocomplete-item').forEach(item => {
                item.addEventListener('click', function() {
                    input.value = this.textContent;
                    resultsDiv.style.display = 'none';
                });
            });
        } else {
            resultsDiv.style.display = 'none';
        }
    }, 300));
    
    // Close on outside click
    document.addEventListener('click', function(e) {
        if (!input.contains(e.target) && !resultsDiv.contains(e.target)) {
            resultsDiv.style.display = 'none';
        }
    });
}


// Export functions for use in other scripts
window.HospitalMS = {
    validateEmail,
    validatePhone,
    validatePassword,
    openModal,
    closeModal,
    showNotification,
    copyToClipboard,
    printElement,
    formatDate,
    formatTime,
    ajaxRequest,
    confirmAction
};

console.log('HospitalMS global object is available.');