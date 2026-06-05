document.addEventListener("DOMContentLoaded", function () {
    const regForm = document.getElementById("registration-form");
    if (!regForm) return;

    const usernameInput = document.getElementById("username");
    const emailInput = document.getElementById("email");
    const phoneInput = document.getElementById("phone");
    const passwordInput = document.getElementById("password");
    const confirmPasswordInput = document.getElementById("confirm_password");

    // Helper: Show Error
    function showError(inputElement, message) {
        const parent = inputElement.closest(".form-group");
        const errorDiv = parent.querySelector(".error-text");
        if (errorDiv) {
            errorDiv.textContent = message;
            errorDiv.style.display = "block";
        }
        inputElement.style.borderColor = "var(--danger)";
    }

    // Helper: Clear Error
    function clearError(inputElement) {
        const parent = inputElement.closest(".form-group");
        const errorDiv = parent.querySelector(".error-text");
        if (errorDiv) {
            errorDiv.style.display = "none";
        }
        inputElement.style.borderColor = "var(--border-color)";
    }

    // Email Validator regex
    function isValidEmail(email) {
        const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return regex.test(email.trim());
    }

    // Phone Validator (exact 10 digits)
    function isValidPhone(phone) {
        const regex = /^\d{10}$/;
        return regex.test(phone.trim());
    }

    // Real-time Validations
    if (usernameInput) {
        usernameInput.addEventListener("blur", () => {
            if (usernameInput.value.trim() === "") {
                showError(usernameInput, "Username is required.");
            } else {
                clearError(usernameInput);
            }
        });
    }

    if (emailInput) {
        emailInput.addEventListener("input", () => {
            if (!isValidEmail(emailInput.value)) {
                showError(emailInput, "Please enter a valid email address (e.g. name@domain.com).");
            } else {
                clearError(emailInput);
            }
        });
    }

    if (phoneInput) {
        phoneInput.addEventListener("input", () => {
            // Strip non-digits
            phoneInput.value = phoneInput.value.replace(/\D/g, "");
            
            if (!isValidPhone(phoneInput.value)) {
                showError(phoneInput, "Phone number must be exactly 10 digits.");
            } else {
                clearError(phoneInput);
            }
        });
    }

    if (passwordInput) {
        passwordInput.addEventListener("input", () => {
            if (passwordInput.value.length < 6) {
                showError(passwordInput, "Password must be at least 6 characters.");
            } else {
                clearError(passwordInput);
            }
            if (confirmPasswordInput && confirmPasswordInput.value !== "") {
                if (passwordInput.value !== confirmPasswordInput.value) {
                    showError(confirmPasswordInput, "Passwords do not match.");
                } else {
                    clearError(confirmPasswordInput);
                }
            }
        });
    }

    if (confirmPasswordInput) {
        confirmPasswordInput.addEventListener("input", () => {
            if (passwordInput.value !== confirmPasswordInput.value) {
                showError(confirmPasswordInput, "Passwords do not match.");
            } else {
                clearError(confirmPasswordInput);
            }
        });
    }

    // Intercept Form Submit
    regForm.addEventListener("submit", function (e) {
        let hasErrors = false;

        // Validate Username
        if (usernameInput && usernameInput.value.trim() === "") {
            showError(usernameInput, "Username is required.");
            hasErrors = true;
        }

        // Validate Email
        if (emailInput && !isValidEmail(emailInput.value)) {
            showError(emailInput, "Please enter a valid email address.");
            hasErrors = true;
        }

        // Validate Phone
        if (phoneInput && !isValidPhone(phoneInput.value)) {
            showError(phoneInput, "Phone number must be exactly 10 digits.");
            hasErrors = true;
        }

        // Validate Password
        if (passwordInput && passwordInput.value.length < 6) {
            showError(passwordInput, "Password must be at least 6 characters.");
            hasErrors = true;
        }

        // Validate Password Match
        if (passwordInput && confirmPasswordInput && passwordInput.value !== confirmPasswordInput.value) {
            showError(confirmPasswordInput, "Passwords do not match.");
            hasErrors = true;
        }

        if (hasErrors) {
            e.preventDefault(); // Stop submission
            
            // Shake the form slightly to indicate error
            const formBox = document.querySelector(".form-container");
            formBox.style.animation = "shake 0.3s ease";
            setTimeout(() => {
                formBox.style.animation = "";
            }, 300);
        }
    });
});

// Add Keyframe for shake animation dynamically
const style = document.createElement('style');
style.innerHTML = `
@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-6px); }
    75% { transform: translateX(6px); }
}
`;
document.head.appendChild(style);
