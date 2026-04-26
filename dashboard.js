// Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Load admin stats if on admin page
    if (document.getElementById('total-movies')) {
        loadAdminStats();
    }
});

// Add movie to watchlist
function addToWatchlist(movieId) {
    fetch('/api/add_to_watchlist', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ movie_id: movieId })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Added to watchlist!', 'success');
        } else {
            showNotification(data.message || 'Error adding to watchlist', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error adding to watchlist', 'error');
    });
}

// Toggle favorite status
function toggleFavorite(movieId) {
    fetch('/api/toggle_favorite', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ movie_id: movieId })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Favorite toggled!', 'success');
        } else {
            showNotification(data.message || 'Error toggling favorite', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error toggling favorite', 'error');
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

// Admin: Load stats
function loadAdminStats() {
    fetch('/api/movies')
        .then(response => response.json())
        .then(movies => {
            document.getElementById('total-movies').textContent = movies.length;
            
            const trending = movies.filter(m => m.is_trending).length;
            document.getElementById('trending-count').textContent = trending;
            
            const upcoming = movies.filter(m => m.is_upcoming).length;
            document.getElementById('upcoming-count').textContent = upcoming;
        })
        .catch(error => console.error('Error loading movie stats:', error));
    
    fetch('/api/users')
        .then(response => response.json())
        .then(users => {
            document.getElementById('total-users').textContent = users.length;
        })
        .catch(error => console.error('Error loading user stats:', error));
}

// Admin: Open movie modal
function openMovieModal() {
    document.getElementById('movieModal').style.display = 'block';
    document.getElementById('modalTitle').textContent = 'Add Movie';
    document.getElementById('movieForm').reset();
    document.getElementById('movieId').value = '';
}

// Admin: Edit movie
function editMovie(movieId) {
    fetch(`/api/movies/${movieId}`)
        .then(response => response.json())
        .then(movie => {
            document.getElementById('movieModal').style.display = 'block';
            document.getElementById('modalTitle').textContent = 'Edit Movie';
            document.getElementById('movieId').value = movie.id;
            
            const form = document.getElementById('movieForm');
            form.querySelector('[name="title"]').value = movie.title || '';
            form.querySelector('[name="genre"]').value = movie.genre || '';
            form.querySelector('[name="release_date"]').value = movie.release_date || '';
            form.querySelector('[name="rating"]').value = movie.rating || '';
            form.querySelector('[name="language"]').value = movie.language || '';
            form.querySelector('[name="description"]').value = movie.description || '';
            form.querySelector('[name="is_trending"]').checked = movie.is_trending || false;
            form.querySelector('[name="is_upcoming"]').checked = movie.is_upcoming || false;
        })
        .catch(error => console.error('Error loading movie:', error));
}

// Admin: Delete movie
function deleteMovie(movieId) {
    if (!confirm('Are you sure you want to delete this movie?')) return;
    
    fetch(`/admin/api/movies/${movieId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Movie deleted successfully', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showNotification(data.message || 'Error deleting movie', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error deleting movie', 'error');
    });
}

// Admin: Handle movie form submission
document.addEventListener('DOMContentLoaded', function() {
    const movieForm = document.getElementById('movieForm');
    if (movieForm) {
        movieForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const movieId = document.getElementById('movieId').value;
            const url = movieId ? `/admin/api/movies/${movieId}` : '/admin/api/movies';
            const method = movieId ? 'PUT' : 'POST';
            
            const formData = new FormData(movieForm);
            
            fetch(url, {
                method: method,
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showNotification(data.message, 'success');
                    document.getElementById('movieModal').style.display = 'none';
                    setTimeout(() => location.reload(), 1000);
                } else {
                    showNotification(data.message || 'Error saving movie', 'error');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showNotification('Error saving movie', 'error');
            });
        });
    }
    
    // Close modal on X click
    const closeBtn = document.querySelector('.modal .close');
    if (closeBtn) {
        closeBtn.addEventListener('click', function() {
            document.getElementById('movieModal').style.display = 'none';
        });
    }
    
    // Close modal on outside click
    window.addEventListener('click', function(e) {
        const modal = document.getElementById('movieModal');
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
});
