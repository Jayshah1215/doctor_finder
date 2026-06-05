document.addEventListener("DOMContentLoaded", function () {
    // Check if we are on the dashboard that contains the doctor CRUD panel
    const crudTable = document.getElementById("doctor-crud-table-body");
    if (!crudTable) return;

    // Elements
    const addDoctorBtn = document.getElementById("add-doctor-btn");
    const doctorModal = document.getElementById("doctor-modal");
    const doctorForm = document.getElementById("doctor-form");
    const closeModalBtn = document.querySelector(".close-modal");
    const modalTitle = document.getElementById("modal-title");
    
    // Hidden inputs & action flags
    const doctorIdInput = document.getElementById("modal-doctor-id");
    const submitBtn = document.getElementById("modal-submit-btn");

    // CSRF Token Helper
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    const csrftoken = getCookie('csrftoken');

    // Open Modal for Creating
    addDoctorBtn.addEventListener("click", () => {
        doctorForm.reset();
        doctorIdInput.value = "";
        modalTitle.textContent = "Register New Doctor Profile";
        submitBtn.textContent = "Save Profile";
        
        // Show credentials inputs since we are creating
        document.getElementById("credentials-section").style.display = "block";
        document.getElementById("username").setAttribute("required", "required");
        document.getElementById("password").setAttribute("required", "required");
        
        doctorModal.style.display = "flex";
    });

    // Close Modal
    closeModalBtn.addEventListener("click", () => {
        doctorModal.style.display = "none";
    });

    window.addEventListener("click", (e) => {
        if (e.target === doctorModal) {
            doctorModal.style.display = "none";
        }
    });

    // Load Doctors List via AJAX (Read)
    function fetchDoctors() {
        fetch('/api/doctors/')
            .then(res => res.json())
            .then(data => {
                crudTable.innerHTML = "";
                data.doctors.forEach(doc => {
                    const row = createDoctorRow(doc);
                    crudTable.appendChild(row);
                });
            })
            .catch(err => console.error("Error loading doctors:", err));
    }

    // Create Table Row Element
    function createDoctorRow(doc) {
        const tr = document.createElement("tr");
        tr.id = `doctor-row-${doc.id}`;
        tr.innerHTML = `
            <td><strong>Dr. ${doc.name}</strong></td>
            <td><span class="profile-spec-tag" style="margin: 0">${doc.specialty}</span></td>
            <td>${doc.phone || 'N/A'}</td>
            <td>$${doc.consultation_fee}</td>
            <td>${doc.availability_hours}</td>
            <td>★ ${doc.rating}</td>
            <td>
                <div class="actions-cell">
                    <button class="btn-icon btn-edit" data-id="${doc.id}" title="Edit Profile">
                        ✎
                    </button>
                    <button class="btn-icon btn-delete" data-id="${doc.id}" title="Delete Profile">
                        🗑
                    </button>
                </div>
            </td>
        `;

        // Attach event listeners to Edit and Delete buttons
        tr.querySelector(".btn-edit").addEventListener("click", () => openEditModal(doc));
        tr.querySelector(".btn-delete").addEventListener("click", () => deleteDoctor(doc.id));

        return tr;
    }

    // Open Modal for Updating (Edit)
    function openEditModal(doc) {
        doctorForm.reset();
        doctorIdInput.value = doc.id;
        modalTitle.textContent = `Update Profile: Dr. ${doc.name}`;
        submitBtn.textContent = "Update Profile";
        
        // Hide credentials section when editing existing
        document.getElementById("credentials-section").style.display = "none";
        document.getElementById("username").removeAttribute("required");
        document.getElementById("password").removeAttribute("required");

        // Split name
        const nameParts = doc.name.split(" ");
        document.getElementById("first_name").value = nameParts[0] || "";
        document.getElementById("last_name").value = nameParts.slice(1).join(" ") || "";
        
        // Match specialty ID by option text
        const specSelect = document.getElementById("specialty");
        for (let i = 0; i < specSelect.options.length; i++) {
            if (specSelect.options[i].text === doc.specialty) {
                specSelect.selectedIndex = i;
                break;
            }
        }

        // Fill inputs
        document.getElementById("email").value = doc.email || "";
        document.getElementById("phone").value = doc.phone;
        document.getElementById("clinic_address").value = doc.clinic_address;
        document.getElementById("consultation_fee").value = doc.consultation_fee;
        document.getElementById("availability_hours").value = doc.availability_hours;
        document.getElementById("bio").value = doc.bio;

        doctorModal.style.display = "flex";
    }

    // Delete Operation (Delete)
    function deleteDoctor(id) {
        if (!confirm("Are you sure you want to delete this doctor profile? This deletes the login account and profile records.")) return;

        fetch(`/api/doctors/${id}/delete/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                const row = document.getElementById(`doctor-row-${id}`);
                if (row) {
                    row.style.transition = "all 0.5s ease";
                    row.style.opacity = "0";
                    row.style.transform = "translateX(50px)";
                    setTimeout(() => {
                        row.remove();
                    }, 500);
                }
            } else {
                alert("Error deleting: " + data.error);
            }
        })
        .catch(err => console.error("Error deleting doctor:", err));
    }

    // Submit Form (Create or Update)
    doctorForm.addEventListener("submit", function (e) {
        e.preventDefault();

        const id = doctorIdInput.value;
        const url = id ? `/api/doctors/${id}/update/` : '/api/doctors/create/';
        const formData = new FormData(doctorForm);

        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.success || data.doctor) {
                doctorModal.style.display = "none";
                doctorForm.reset();
                
                // Refresh list or modify row directly
                if (id) {
                    // Update row
                    const oldRow = document.getElementById(`doctor-row-${id}`);
                    const newRow = createDoctorRow(data.doctor);
                    if (oldRow) {
                        oldRow.replaceWith(newRow);
                    }
                } else {
                    // Append row
                    const newRow = createDoctorRow(data.doctor);
                    crudTable.appendChild(newRow);
                }
            } else {
                alert("Error saving profile: " + (data.error || "Unknown error"));
            }
        })
        .catch(err => {
            console.error("Error processing form:", err);
            alert("Error sending request to server.");
        });
    });

    // Initial load
    fetchDoctors();
});
