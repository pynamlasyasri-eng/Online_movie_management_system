from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import bcrypt
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
db = SQLAlchemy(app)

# Ensure upload folders exist
os.makedirs('static/images/posters', exist_ok=True)
os.makedirs('static/uploads/avatars', exist_ok=True)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(500))
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    poster_url = db.Column(db.String(500))
    genre = db.Column(db.String(100))
    release_date = db.Column(db.Date)
    rating = db.Column(db.Float)
    language = db.Column(db.String(50))
    description = db.Column(db.Text)
    trailer_url = db.Column(db.String(500))
    is_trending = db.Column(db.Boolean, default=False)
    is_upcoming = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Watchlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movie.id'), nullable=False)
    is_watched = db.Column(db.Boolean, default=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    movie = db.relationship('Movie', backref='watchlist_entries')

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered', 'error')
            return render_template('auth/register.html')
        
        if len(password) < 8:
            flash('Password must be at least 8 characters', 'error')
            return render_template('auth/register.html')
        
        if not any(c.isupper() for c in password):
            flash('Password must contain at least one uppercase letter', 'error')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('auth/register.html')
            
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        user = User(full_name=full_name, email=email, password_hash=password_hash)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            session['user_id'] = user.id
            session['user_name'] = user.full_name
            session['user_email'] = user.email
            session['is_admin'] = user.is_admin
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('auth/login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    trending_movies = Movie.query.filter_by(is_trending=True).limit(6).all()
    latest_movies = Movie.query.order_by(Movie.created_at.desc()).limit(8).all()
    
    return render_template('dashboard/index.html', 
                         trending_movies=trending_movies,
                         latest_movies=latest_movies)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/admin')
def admin():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    return render_template('admin/index.html')

@app.route('/admin/movies')
def admin_movies():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    movies = Movie.query.all()
    return render_template('admin/movies.html', movies=movies)

@app.route('/admin/users')
def admin_users():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard/profile.html')

@app.route('/watchlist')
def watchlist():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard/watchlist.html')

# API Routes
@app.route('/api/movies')
def get_movies():
    movies = Movie.query.all()
    return jsonify([{
        'id': m.id,
        'title': m.title,
        'poster_url': m.poster_url,
        'genre': m.genre,
        'release_date': m.release_date.strftime('%Y-%m-%d') if m.release_date else '',
        'rating': m.rating,
        'language': m.language,
        'description': m.description[:150] + '...' if m.description else ''
    } for m in movies])

@app.route('/api/movies/<int:movie_id>')
def get_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    return jsonify({
        'id': movie.id,
        'title': movie.title,
        'genre': movie.genre,
        'release_date': movie.release_date.isoformat() if movie.release_date else None,
        'rating': float(movie.rating) if movie.rating else None,
        'language': movie.language,
        'description': movie.description,
        'trailer_url': movie.trailer_url,
        'is_trending': movie.is_trending,
        'is_upcoming': movie.is_upcoming
    })

@app.route('/api/add_to_watchlist', methods=['POST'])
def add_to_watchlist():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'}), 401
    
    data = request.json
    movie_id = data.get('movie_id')
    
    if not movie_id:
        return jsonify({'success': False, 'message': 'Movie ID required'}), 400
    
    existing = Watchlist.query.filter_by(user_id=session['user_id'], movie_id=movie_id).first()
    if existing:
        return jsonify({'success': False, 'message': 'Movie already in watchlist'}), 400
    
    watchlist_item = Watchlist(user_id=session['user_id'], movie_id=movie_id)
    db.session.add(watchlist_item)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Added to watchlist'})

@app.route('/api/toggle_favorite', methods=['POST'])
def toggle_favorite():
    data = request.json
    return jsonify({'success': True, 'message': 'Favorite toggled'})

@app.route('/admin/api/movies/<int:movie_id>', methods=['DELETE'])
def delete_movie(movie_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    movie = Movie.query.get_or_404(movie_id)
    db.session.delete(movie)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Movie deleted successfully'})

@app.route('/admin/api/movies', methods=['POST'])
@app.route('/admin/api/movies/<int:movie_id>', methods=['PUT'])
def save_movie(movie_id=None):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    title = request.form.get('title')
    
    if movie_id:
        movie = Movie.query.get_or_404(movie_id)
        message = 'Movie updated successfully'
    else:
        movie = Movie(title=title)
        db.session.add(movie)
        message = 'Movie added successfully'
    
    movie.title = request.form.get('title')
    movie.genre = request.form.get('genre')
    release_date_str = request.form.get('release_date')
    if release_date_str:
        try:
            movie.release_date = datetime.strptime(release_date_str, '%Y-%m-%d').date()
        except ValueError:
            movie.release_date = None
    else:
        movie.release_date = None
    movie.rating = float(request.form.get('rating') or 0)
    movie.language = request.form.get('language')
    movie.description = request.form.get('description')
    movie.trailer_url = request.form.get('trailer_url')
    movie.is_trending = 'is_trending' in request.form
    movie.is_upcoming = 'is_upcoming' in request.form
    
    if 'poster' in request.files:
        file = request.files['poster']
        if file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join('static/images/posters', filename)
            file.save(filepath)
            movie.poster_url = f'/static/images/posters/{filename}'
    
    db.session.commit()
    return jsonify({'success': True, 'message': message})

@app.route('/api/users/<int:user_id>')
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({
        'id': user.id,
        'full_name': user.full_name,
        'email': user.email,
        'is_admin': user.is_admin,
        'created_at': user.created_at.isoformat() if user.created_at else None
    })

@app.route('/admin/api/users/<int:user_id>/role', methods=['PATCH'])
def update_user_role(user_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    user = User.query.get_or_404(user_id)
    data = request.json
    user.is_admin = data.get('is_admin', user.is_admin)
    db.session.commit()
    
    role = 'Admin' if user.is_admin else 'User'
    return jsonify({
        'success': True, 
        'message': f'User {role.lower()}ed successfully'
    })

@app.route('/admin/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    user = User.query.get_or_404(user_id)
    if user.is_admin and session['user_id'] != user_id:
        return jsonify({'success': False, 'message': 'Cannot delete another admin'}), 403
    
    db.session.delete(user)
    db.session.commit()
    return jsonify({'success': True, 'message': 'User deleted successfully'})

@app.route('/admin/api/users/bulk', methods=['POST'])
def bulk_user_action():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    data = request.json
    user_ids = data.get('user_ids', [])
    action = data.get('action')
    
    success_count = 0
    for uid in user_ids:
        user = User.query.get(uid)
        if user:
            if action == 'make_admin':
                user.is_admin = True
            elif action == 'remove_admin':
                if session['user_id'] != uid:
                    user.is_admin = False
            success_count += 1
    
    db.session.commit()
    return jsonify({
        'success': True, 
        'message': f'Updated {success_count} users successfully'
    })

@app.route('/api/profile/stats')
def profile_stats():
    if 'user_id' not in session:
        return jsonify({}), 401
    
    watchlist_count = Watchlist.query.filter_by(user_id=session['user_id']).count()
    
    stats = {
        'watchlist': watchlist_count,
        'favorites': 0,
        'ratings': 0,
        'reviews': 0
    }
    return jsonify(stats)

@app.route('/api/profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    full_name = request.form.get('full_name', user.full_name)
    
    user.full_name = full_name
    session['user_name'] = full_name
    
    if 'avatar' in request.files:
        file = request.files['avatar']
        if file.filename:
            filename = f"{user_id}_{secure_filename(file.filename)}"
            filepath = os.path.join('static/uploads/avatars', filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            file.save(filepath)
            user.avatar_url = f"/static/uploads/avatars/{filename}"
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Profile updated',
        'avatar_initial': full_name[0].upper() if full_name else 'U'
    })

@app.route('/api/change-password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    user = User.query.get(session['user_id'])
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    
    if not bcrypt.checkpw(current_password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'success': False, 'message': 'Current password incorrect'}), 400
    
    if new_password != request.form.get('confirm_password'):
        return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
    
    if len(new_password) < 8 or not any(c.isupper() for c in new_password):
        return jsonify({'success': False, 'message': 'Password does not meet requirements'}), 400
    
    user.password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Password changed successfully'})

@app.route('/api/watchlist')
def get_watchlist():
    if 'user_id' not in session:
        return jsonify({'movies': []})
    
    watchlist_items = Watchlist.query.filter_by(user_id=session['user_id']).all()
    movies = []
    for item in watchlist_items:
        m = item.movie
        if m:
            movies.append({
                'id': m.id,
                'title': m.title,
                'poster_url': m.poster_url,
                'rating': m.rating,
                'genre': m.genre,
                'is_watched': item.is_watched,
                'added_at': item.added_at.strftime('%Y-%m-%d') if item.added_at else ''
            })
    
    return jsonify({'movies': movies})

@app.route('/api/favorites')
def get_favorites():
    if 'user_id' not in session:
        return jsonify({'movies': []})
    
    return jsonify({'movies': []})

@app.route('/api/watchlist/<int:movie_id>', methods=['DELETE'])
def remove_from_watchlist(movie_id):
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    item = Watchlist.query.filter_by(user_id=session['user_id'], movie_id=movie_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Removed from watchlist'})
    
    return jsonify({'success': False, 'message': 'Not found in watchlist'})

@app.route('/api/watchlist/<int:movie_id>/watched', methods=['POST'])
def mark_watched(movie_id):
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    item = Watchlist.query.filter_by(user_id=session['user_id'], movie_id=movie_id).first()
    if item:
        item.is_watched = not item.is_watched
        db.session.commit()
        return jsonify({'success': True, 'message': 'Marked as watched' if item.is_watched else 'Marked as unwatched'})
    
    return jsonify({'success': False, 'message': 'Not found in watchlist'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
