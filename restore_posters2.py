import urllib.request
import ssl
import os
from app import app, db, Movie

app.app_context().push()

# Try TMDB image CDN
sources = {
    'Baahubali: The Beginning': 'https://image.tmdb.org/t/p/w500/3PFWCbP2Krl5zWVaHxx2BY3PRxC.jpg',
    'RRR': 'https://image.tmdb.org/t/p/w500/nEufqmAf6Vw1eW8q2l5Z2sK1vXr.jpg',
    'Pushpa: The Rise': 'https://image.tmdb.org/t/p/w500/1Qd1vUBC3bO20Y1t1x0z1j1QZ2w.jpg',
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
    'Referer': 'https://www.themoviedb.org/',
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for title, url in sources.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
                data = response.read()
                print(f'{title}: HTTP {response.status}, size={len(data)}')
                if len(data) > 20000:
                    filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                    filepath = os.path.join('static/images/posters', filename)
                    with open(filepath, 'wb') as f:
                        f.write(data)
                    movie.poster_url = f'/static/images/posters/{filename}'
                    print(f'  >>> RESTORED!')
                else:
                    print(f'  >>> Too small, keeping generated')
        except Exception as e:
            print(f'  >>> Error: {e}')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('Done!')
