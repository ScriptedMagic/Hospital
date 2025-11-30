// Form Validation JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initializeFormValidation();
    initializeRealTimeValidation();
    initializePasswordValidation();
    initializeDateTimeValidation();
});

// ==================== FORM VALIDATION SETUP ====================
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!validateForm(this)) {
                event.preventDefault();
                event.stopPropagation();
                
                // Scroll to first error
                const firstError = this.querySelector('.is-invalid');
                if (firstError) {
                    firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    firstError.focus();
                }
            }
            
            this.classList.add('was-validated');
        });
    });
}

function validateForm(form) {
    let isValid = true;
    const inputs = form.querySelectorAll('input, select, textarea');
    
    inputs.forEach(input => {
        if (!validateInput(input)) {
            isValid = false;
        }
    });
    
    return isValid;
}

// ==================== REAL-TIME VALIDATION ====================
function initializeRealTimeValidation() {
    const inputs = document.querySelectorAll('input, select, textarea');
    
    inputs.forEach(input => {
        // Validate on blur
        input.addEventListener('blur', function() {
            validateInput(this);
        });
        
        // Clear error on input
        input.addEventListener('input', function() {
            if (this.classList.contains('is-invalid')) {
                validateInput(this);
            }
        });
    });
}

function validateInput(input) {
    // Skip if input is disabled or readonly
    if (input.disabled || input.readOnly) return true;
    
    let isValid = true;
    let errorMessage = '';
    
    // Required validation
    if (input.hasAttribute('required') && !input.value.trim()) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Type-specific validation
    if (isValid && input.value.trim()) {
        switch(input.type) {
            case 'email':
                if (!validateEmail(input.value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid email address';
                }
                break;
                
            case 'tel':
                if (!validatePhone(input.value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid phone number';
                }
                break;
                
            case 'number':
                if (!validateNumber(input)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid number';
                }
                break;
                
            case 'date':
                if (!validateDate(input)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid date';
                }
                break;
                
            case 'time':
                if (!validateTime(input)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid time';
                }
                break;
                
            case 'url':
                if (!validateURL(input.value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid URL';
                }
                break;
        }
    }
    
    // Pattern validation
    if (isValid && input.hasAttribute('pattern')) {
        const pattern = new RegExp(input.getAttribute('pattern'));
        if (!pattern.test(input.value)) {
            isValid = false;
            errorMessage = input.getAttribute('title') || 'Invalid format';
        }
    }
    
    // Min/Max length validation
    if (isValid && input.hasAttribute('minlength')) {
        const minLength = parseInt(input.getAttribute('minlength'));
        if (input.value.length < minLength) {
            isValid = false;
            errorMessage = `Minimum ${minLength} characters required`;
        }
    }
    
    if (isValid && input.hasAttribute('maxlength')) {
        const maxLength = parseInt(input.getAttribute('maxlength'));
        if (input.value.length > maxLength) {
            isValid = false;
            errorMessage = `Maximum ${maxLength} characters allowed`;
        }
    }
    
    // Custom validation attribute
    if (isValid && input.hasAttribute('data-validate')) {
        const validationType = input.getAttribute('data-validate');
        const customValidation = customValidations[validationType];
        
        if (customValidation && !customValidation.test(input.value)) {
            isValid = false;
            errorMessage = input.getAttribute('data-error-message') || 'Invalid input';
        }
    }
    
    // Update UI
    updateValidationUI(input, isValid, errorMessage);
    
    return isValid;
}

function updateValidationUI(input, isValid, errorMessage) {
    const formGroup = input.closest('.form-group');
    
    if (isValid) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
        
        if (formGroup) {
            const feedback = formGroup.querySelector('.invalid-feedback');
            if (feedback) feedback.style.display = 'none';
        }
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
        
        if (formGroup) {
            let feedback = formGroup.querySelector('.invalid-feedback');
            if (!feedback) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                input.parentNode.appendChild(feedback);
            }
            feedback.textContent = errorMessage;
            feedback.style.display = 'block';
        }
    }
}

// ==================== VALIDATION FUNCTIONS ====================
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email.toLowerCase());
}

function validatePhone(phone) {
    // Remove all non-digit characters
    const cleaned = phone.replace(/\D/g, '');
    // Check if it's 10 digits
    return cleaned.length === 10;
}

function validateNumber(input) {
    const value = parseFloat(input.value);
    
    if (isNaN(value)) return false;
    
    if (input.hasAttribute('min')) {
        const min = parseFloat(input.getAttribute('min'));
        if (value < min) return false;
    }
    
    if (input.hasAttribute('max')) {
        const max = parseFloat(input.getAttribute('max'));
        if (value > max) return false;
    }
    
    return true;
}

function validateDate(input) {
    const date = new Date(input.value);
    
    if (isNaN(date.getTime())) return false;
    
    if (input.hasAttribute('min')) {
        const minDate = new Date(input.getAttribute('min'));
        if (date < minDate) return false;
    }
    
    if (input.hasAttribute('max')) {
        const maxDate = new Date(input.getAttribute('max'));
        if (date > maxDate) return false;
    }
    
    return true;
}

function validateTime(input) {
    const timePattern = /^([01]\d|2[0-3]):([0-5]\d)$/;
    return timePattern.test(input.value);
}

function validateURL(url) {
    try {
        new URL(url);
        return true;
    } catch {
        return false;
    }
}

// ==================== PASSWORD VALIDATION ====================
function initializePasswordValidation() {
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    
    passwordInputs.forEach(input => {
        // Add password strength indicator
        if (input.name === 'password' && !input.name.includes('confirm')) {
            addPasswordStrengthIndicator(input);
        }
        
        // Password confirmation validation
        const confirmInput = document.querySelector(`input[name="confirm_password"], input[name="password_confirm"]`);
        if (confirmInput && input.name === 'password') {
            confirmInput.addEventListener('input', function() {
                validatePasswordMatch(input, confirmInput);
            });
            
            input.addEventListener('input', function() {
                if (confirmInput.value) {
                    validatePasswordMatch(input, confirmInput);
                }
            });
        }
    });
}

function addPasswordStrengthIndicator(input) {
    const container = document.createElement('div');
    container.className = 'password-strength-indicator';
    container.innerHTML = `
        <div class="strength-bar">
            <div class="strength-bar-fill"></div>
        </div>
        <div class="strength-text"></div>
        <div class="password-requirements">
            <div class="requirement" data-requirement="length">
                <span class="requirement-icon">○</span>
                At least 8 characters
            </div>
            <div class="requirement" data-requirement="uppercase">
                <span class="requirement-icon">○</span>
                One uppercase letter
            </div>
            <div class="requirement" data-requirement="lowercase">
                <span class="requirement-icon">○</span>
                One lowercase letter
            </div>
            <div class="requirement" data-requirement="number">
                <span class="requirement-icon">○</span>
                One number
            </div>
        </div>
    `;
    
    input.parentNode.appendChild(container);
    
    input.addEventListener('input', function() {
        updatePasswordStrength(this, container);
    });
}

function updatePasswordStrength(input, container) {
    const password = input.value;
    const fill = container.querySelector('.strength-bar-fill');
    const text = container.querySelector('.strength-text');
    
    const requirements = {
        length: password.length >= 8,
        uppercase: /[A-Z]/.test(password),
        lowercase: /[a-z]/.test(password),
        number: /[0-9]/.test(password)
    };
    
    // Update requirement checks
    for (let req in requirements) {
        const reqElement = container.querySelector(`[data-requirement="${req}"]`);
        const icon = reqElement.querySelector('.requirement-icon');
        
        if (requirements[req]) {
            reqElement.classList.add('met');
            icon.textContent = '✓';
        } else {
            reqElement.classList.remove('met');
            icon.textContent = '○';
        }
    }
    
    // Calculate strength
    const metCount = Object.values(requirements).filter(Boolean).length;
    const strength = (metCount / 4) * 100;
    
    fill.style.width = strength + '%';
    
    // Update color and text
    if (strength === 0) {
        fill.style.backgroundColor = '#ddd';
        text.textContent = '';
    } else if (strength < 50) {
        fill.style.backgroundColor = '#e74c3c';
        text.textContent = 'Weak';
        text.style.color = '#e74c3c';
    } else if (strength < 75) {
        fill.style.backgroundColor = '#f39c12';
        text.textContent = 'Fair';
        text.style.color = '#f39c12';
    } else if (strength < 100) {
        fill.style.backgroundColor = '#3498db';
        text.textContent = 'Good';
        text.style.color = '#3498db';
    } else {
        fill.style.backgroundColor = '#27ae60';
        text.textContent = 'Strong';
        text.style.color = '#27ae60';
    }
}

function validatePasswordMatch(passwordInput, confirmInput) {
    if (passwordInput.value !== confirmInput.value) {
        updateValidationUI(confirmInput, false, 'Passwords do not match');
        return false;
    } else {
        updateValidationUI(confirmInput, true, '');
        return true;
    }
}

// ==================== DATE & TIME VALIDATION ====================
function initializeDateTimeValidation() {
    // Set minimum date to today for appointment booking
    const appointmentDateInputs = document.querySelectorAll('input[name="date"][type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    appointmentDateInputs.forEach(input => {
        if (!input.hasAttribute('min')) {
            input.setAttribute('min', today);
        }
        
        // Set maximum to 7 days from now for patient bookings
        if (input.closest('form')?.id === 'bookAppointmentForm') {
            const maxDate = new Date();
            maxDate.setDate(maxDate.getDate() + 7);
            input.setAttribute('max', maxDate.toISOString().split('T')[0]);
        }
    });
    
    // Validate appointment time (business hours: 9 AM - 5 PM)
    const appointmentTimeInputs = document.querySelectorAll('input[name="time"][type="time"]');
    
    appointmentTimeInputs.forEach(input => {
        input.addEventListener('change', function() {
            const time = this.value;
            const [hours] = time.split(':');
            const hour = parseInt(hours);
            
            if (hour < 9 || hour >= 17) {
                updateValidationUI(this, false, 'Please select a time between 9:00 AM and 5:00 PM');
            } else {
                checkAppointmentConflict(this);
            }
        });
    });
}

function checkAppointmentConflict(timeInput) {
    const form = timeInput.closest('form');
    const dateInput = form.querySelector('input[name="date"]');
    const doctorId = form.querySelector('input[name="doctor_id"]')?.value;
    
    if (!dateInput || !doctorId) return;
    
    const date = dateInput.value;
    const time = timeInput.value;
    
    // Check via API
    fetch(`/api/appointments/check-conflict?doctor_id=${doctorId}&date=${date}&time=${time}`)
        .then(response => response.json())
        .then(data => {
            if (data.conflict) {
                updateValidationUI(timeInput, false, 'This time slot is already booked');
            } else {
                updateValidationUI(timeInput, true, '');
            }
        })
        .catch(error => console.error('Error checking conflict:', error));
}

// ==================== CUSTOM VALIDATIONS ====================
const customValidations = {
    'age': {
        test: (value) => {
            const age = parseInt(value);
            return age >= 0 && age <= 150;
        }
    },
    'experience': {
        test: (value) => {
            const exp = parseInt(value);
            return exp >= 0 && exp <= 60;
        }
    },
    'alphanumeric': {
        test: (value) => /^[a-zA-Z0-9]+$/.test(value)
    },
    'alphabetic': {
        test: (value) => /^[a-zA-Z\s]+$/.test(value)
    }
};

// ==================== FILE UPLOAD VALIDATION ====================
function validateFileUpload(input) {
    const file = input.files[0];
    
    if (!file) return true;
    
    // Check file size (max 5MB)
    const maxSize = 5 * 1024 * 1024;
    if (file.size > maxSize) {
        updateValidationUI(input, false, 'File size must be less than 5MB');
        return false;
    }
    
    // Check file type
    const allowedTypes = input.getAttribute('accept')?.split(',').map(t => t.trim()) || [];
    if (allowedTypes.length > 0) {
        const fileType = file.type;
        const fileExtension = '.' + file.name.split('.').pop();
        
        const isAllowed = allowedTypes.some(type => {
            return fileType === type || fileExtension === type;
        });
        
        if (!isAllowed) {
            updateValidationUI(input, false, 'Invalid file type');
            return false;
        }
    }
    
    updateValidationUI(input, true, '');
    return true;
}

// Add file upload listeners
document.querySelectorAll('input[type="file"]').forEach(input => {
    input.addEventListener('change', function() {
        validateFileUpload(this);
    });
});

// ==================== UTILITY FUNCTIONS ====================
function clearFormValidation(form) {
    form.classList.remove('was-validated');
    
    const inputs = form.querySelectorAll('.is-invalid, .is-valid');
    inputs.forEach(input => {
        input.classList.remove('is-invalid', 'is-valid');
    });
    
    const feedbacks = form.querySelectorAll('.invalid-feedback');
    feedbacks.forEach(feedback => {
        feedback.style.display = 'none';
    });
}

// Reset validation on form reset
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('reset', function() {
        clearFormValidation(this);
    });
});