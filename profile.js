// Profile JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Load profile stats
    loadProfileStats();
    
    // Handle profile form submission
    const profileForm = document.getElementById('profile-form');
    if (profileForm) {
        profileForm.addEventListener('submit', function(e) {
            e.preventDefault();
            updateProfile();
        });
    }
    
    // Handle password form submission
    const passwordForm = document.getElementById('password-form');
    if (passwordForm) {
        passwordForm.addEventListener('submit', function(e) {
            e.preventDefault();
            changePassword();
        });
    }
});

// Load profile stats
function loadProfileStats() {
    fetch('/api/profile/stats')
        .then(response => response.json())
        .then(stats => {
            const statItems = document.querySelectorAll('.profile-stats .stat-item h3');
            if (statItems.length >= 4) {
                statItems[0].textContent = stats.watchlist || 0;
                statItems[1].textContent = stats.favorites || 0;
                statItems[2].textContent = stats.ratings || 0;
                statItems[3].textContent = stats.reviews || 0;
            }
        })
        .catch(error => console.error('Error loading profile stats:', error));
}

// Update profile
function updateProfile() {
    const form = document.getElementById('profile-form');
    const formData = new FormData(form);
    
    fetch('/api/profile', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Profile updated successfully!', 'success');
            // Update avatar initial if name changed
            const avatarInitial = document.querySelector('.avatar-initial');
            if (avatarInitial && data.avatar_initial) {
                avatarInitial.textContent = data.avatar_initial;
            }
        } else {
            showNotification(data.message || 'Error updating profile', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating profile', 'error');
    });
}

// Change password
function changePassword() {
    const form = document.getElementById('password-form');
    const formData = new FormData(form);
    
    // Client-side validation
    const newPassword = form.querySelector('[name="new_password"]').value;
    const confirmPassword = form.querySelector('[name="confirm_password"]').value;
    
    if (newPassword !== confirmPassword) {
        showNotification('Passwords do not match', 'error');
        return;
    }
    
    if (newPassword.length < 8 || !/[A-Z]/.test(newPassword)) {
        showNotification('Password must be at least 8 characters with 1 uppercase letter', 'error');
        return;
    }
    
    fetch('/api/change-password', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Password changed successfully!', 'success');
            form.reset();
        } else {
            showNotification(data.message || 'Error changing password', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error changing password', 'error');
    });
}

// Show notification
function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 5px;
        color: white;
        font-weight: bold;
        z-index: 10000;
        background-color: ${type === 'success' ? '#28a745' : '#dc3545'};
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    `;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.5s';
        setTimeout(() => notification.remove(), 500);
    }, 3000);
}
