// Watchlist JavaScript

document.addEventListener('DOMContentLoaded', function() {
    loadWatchlist();
});

// Load user's watchlist
function loadWatchlist() {
    fetch('/api/watchlist')
        .then(response => response.json())
        .then(data => {
            const grid = document.getElementById('watchlist-grid');
            const emptyState = document.getElementById('empty-watchlist');
            
            if (!data.movies || data.movies.length === 0) {
                grid.innerHTML = '';
                emptyState.style.display = 'block';
                return;
            }
            
            emptyState.style.display = 'none';
            grid.innerHTML = data.movies.map(movie => `
                <div class="movie-card">
                    <div class="movie-poster">
                        ${movie.poster_url ? 
                            `<img src="${movie.poster_url}" alt="${movie.title}">` : 
                            `<div class="no-poster"><i class="fas fa-film"></i></div>`
                        }
                        <div class="movie-overlay">
                            <button class="btn-watched" onclick="toggleWatched(${movie.id})" title="${movie.is_watched ? 'Mark unwatched' : 'Mark watched'}">
                                <i class="fas fa-${movie.is_watched ? 'eye-slash' : 'eye'}"></i>
                            </button>
                            <button class="btn-remove" onclick="removeFromWatchlist(${movie.id})" title="Remove">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                        ${movie.is_watched ? '<div class="watched-badge"><i class="fas fa-check"></i> Watched</div>' : ''}
                    </div>
                    <div class="movie-info">
                        <h3>${movie.title}</h3>
                        <div class="movie-meta">
                            <span class="genre">${movie.genre || 'N/A'}</span>
                            <span class="rating"><i class="fas fa-star"></i> ${movie.rating || 'N/A'}</span>
                        </div>
                        <small class="added-date">Added: ${movie.added_at || 'Recently'}</small>
                    </div>
            `).join('');
        })
        .catch(error => {
            console.error('Error loading watchlist:', error);
            showNotification('Error loading watchlist', 'error');
        });
}

// Open Add Movie Modal
function openAddMovieModal() {
    document.getElementById('addMovieModal').style.display = 'block';
    loadAvailableMovies();
}

// Close Add Movie Modal
function closeAddMovieModal() {
    document.getElementById('addMovieModal').style.display = 'none';
}

// Load all available movies
function loadAvailableMovies() {
    fetch('/api/movies')
        .then(response => response.json())
        .then(data => {
            const grid = document.getElementById('available-movies');
            if (!data || data.length === 0) {
                grid.innerHTML = '<p class="text-center">No movies available</p>';
                return;
            }
            renderAvailableMovies(data);
        })
        .catch(error => console.error('Error loading movies:', error));
}

// Render available movies
function renderAvailableMovies(movies) {
    const grid = document.getElementById('available-movies');
    grid.innerHTML = movies.map(movie => `
        <div class="movie-card" style="cursor: pointer;" onclick="addToWatchlist(${movie.id})">
            <div class="movie-poster">
                ${movie.poster_url ? 
                    `<img src="${movie.poster_url}" alt="${movie.title}">` : 
                    `<div class="no-poster"><i class="fas fa-film"></i></div>`
                }
                <div class="movie-overlay">
                    <button class="btn-watchlist" onclick="event.stopPropagation(); addToWatchlist(${movie.id})">
                        <i class="fas fa-plus"></i> Add
                    </button>
                </div>
            <div class="movie-info">
                <h3>${movie.title}</h3>
                <div class="movie-meta">
                    <span class="genre">${movie.genre || 'N/A'}</span>
                    <span class="rating"><i class="fas fa-star"></i> ${movie.rating || 'N/A'}</span>
                </div>
        </div>
    `).join('');
}

// Search movies
function searchMovies(query) {
    fetch('/api/movies')
        .then(response => response.json())
        .then(data => {
            const filtered = data.filter(m => 
                m.title.toLowerCase().includes(query.toLowerCase()) ||
                (m.genre && m.genre.toLowerCase().includes(query.toLowerCase()))
            );
            renderAvailableMovies(filtered);
        })
        .catch(error => console.error('Error searching movies:', error));
}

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
            closeAddMovieModal();
            loadWatchlist();
        } else {
            showNotification(data.message || 'Error adding to watchlist', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error adding to watchlist', 'error');
    });
}

// Remove from watchlist
function removeFromWatchlist(movieId) {
    if (!confirm('Remove this movie from your watchlist?')) return;
    
    fetch(`/api/watchlist/${movieId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Removed from watchlist', 'success');
            loadWatchlist();
        } else {
            showNotification(data.message || 'Error removing', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error removing from watchlist', 'error');
    });
}

// Toggle watched status
function toggleWatched(movieId) {
    fetch(`/api/watchlist/${movieId}/watched`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(data.message, 'success');
            loadWatchlist();
        } else {
            showNotification(data.message || 'Error', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating status', 'error');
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

// Close modal on outside click
window.addEventListener('click', function(e) {
    const modal = document.getElementById('addMovieModal');
    if (e.target === modal) {
        closeAddMovieModal();
    }
});
