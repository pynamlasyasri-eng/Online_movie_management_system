import urllib.request
import ssl
import os
import requests
from app import app, db, Movie

app.app_context().push()

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Try multiple image sources for each movie
sources = {
    'Baahubali: The Beginning': [
        'https://upload.wikimedia.org/wikipedia/en/5/5f/Baahubali_The_Beginning_poster.jpg',
        'https://www.themoviedb.org/t/p/w500/9kKXn49GLYQ9fVjDz6qDgC7sH2d.jpg',
    ],
    'RRR': [
        'https://upload.wikimedia.org/wikipedia/en/d/d7/RRR_Poster.jpg',
        'https://www.themoviedb.org/t/p/w500/wE0I6efAW4cDDmDQWcTtDydfEEo.jpg',
    ],
    'Pushpa: The Rise': [
        'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_-_The_Rise.jpg',
        'https://www.themoviedb.org/t/p/w500/cC//YdG5blhDwOF8ZRLH6shFFLdP74.jpg',
    ],
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
}

session = requests.Session()

for title, urls in sources.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        for url in urls:
            try:
                response = session.get(url, headers=headers, timeout=30, allow_redirects=True)
                print(f'  {title} -> {url}: HTTP {response.status_code}, size={len(response.content)}')
                
                if response.status_code == 200 and len(response.content) > 20000:
                    filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                    filepath = os.path.join('static/images/posters', filename)
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    movie.poster_url = f'/static/images/posters/{filename}'
                    print(f'  >>> RESTORED: {title} with {len(response.content)} bytes from {url}')
                    break
                else:
                    print(f'  >>> Failed: size too small or HTTP error')
            except Exception as e:
                print(f'  >>> Error with {url}: {e}')
        else:
            print(f'  >>> ALL SOURCES FAILED for {title}')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('Done!')
