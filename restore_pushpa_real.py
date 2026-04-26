import urllib.request
import ssl
import os
from app import app, db, Movie

app.app_context().push()

# Multiple alternative URLs for Pushpa
urls = [
    # Corrected Wikipedia URL (spaces not hyphens)
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_The_Rise.jpg',
    # TMDB alternatives
    'https://image.tmdb.org/t/p/original/q//Nz24r3r5R6XkVfKA87EpH5K0x4t.jpg',
    # IMDB alternatives
    'https://m.media-amazon.com/images/M/MV5BNmM2MWQ0NzQtM2QyYS00MjcyLWI1NzctZTU1MzJkNzQ3N2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_.jpg',
    'https://m.media-amazon.com/images/M/MV5BY2Q1ZTAzNzMtMzU5OC00NjNkLWI1ZjctN2Q0NjE5NzVhN2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_FMjpg_UX1000_.jpg',
    # Alternative versions
    'https://image.tmdb.org/t/p/w500/cC//YdG5blhDwOF8ZRLH6shFFLdP74.jpg',
    'https://image.tmdb.org/t/p/w500/1Qd1vUBC3bO20Y1t1x0z1j1QZ2w.jpg',
    'https://image.tmdb.org/t/p/original/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://www.themoviedb.org/',
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

movie = Movie.query.filter_by(title='Pushpa: The Rise').first()

success = False
for url in urls:
    try:
        print(f'Trying: {url}')
        req = urllib.request.Request(url, headers=headers)
        r = urllib.request.urlopen(req, context=ctx, timeout=30)
        data = r.read()
        print(f'  Status: {r.status}, Size: {len(data)}')
        
        if len(data) > 20000:
            filepath = 'static/images/posters/pushpa_the_rise.jpg'
            with open(filepath, 'wb') as f:
                f.write(data)
            if movie:
                movie.poster_url = '/static/images/posters/pushpa_the_rise.jpg'
            success = True
            print(f'  >>> SUCCESS! Restored Pushpa poster!')
            break
        else:
            print(f'  >>> Too small ({len(data)} bytes), skipping')
    except Exception as e:
        print(f'  >>> Error: {e}')

if not success:
    print('All URLs failed. Keeping generated version.')
    if movie and not movie.poster_url:
        movie.poster_url = '/static/images/posters/pushpa_the_rise.jpg'

if movie:
    db.session.commit()
    print('Done!')
else:
    print('Pushpa movie not found in database!')
