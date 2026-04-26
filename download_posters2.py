import requests
import os
from app import app, db, Movie
from PIL import Image

app.app_context().push()

# Try multiple sources for each poster
poster_sources = {
    'Baahubali: The Beginning': [
        'https://upload.wikimedia.org/wikipedia/en/5/5f/Baahubali_The_Beginning_poster.jpg',
    ],
    'Baahubali 2: The Conclusion': [
        'https://upload.wikimedia.org/wikipedia/en/f/f9/Baahubali_the_Conclusion.jpg',
    ],
    'RRR': [
        'https://upload.wikimedia.org/wikipedia/en/d/d7/RRR_Poster.jpg',
    ],
    'Pushpa: The Rise': [
        'https://upload.wikimedia.org/wikipedia/en/7/75/Pushpa_-_The_Rise_%282021_film%29.jpg',
    ],
    'Kantara': [
        'https://upload.wikimedia.org/wikipedia/en/6/62/Kantara_film_poster.jpg',
    ],
    'Arjun Reddy': [
        'https://upload.wikimedia.org/wikipedia/en/2/2d/Arjun_Reddy.jpg',
    ],
    'Mahanati': [
        'https://upload.wikimedia.org/wikipedia/en/6/6f/Mahanati_poster.jpg',
    ],
    'Magadheera': [
        'https://upload.wikimedia.org/wikipedia/en/1/15/Magadheera_poster.jpg',
    ]
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
    'Referer': 'https://www.google.com/'
}

for movie in Movie.query.all():
    urls = poster_sources.get(movie.title, [])
    downloaded = False
    
    for url in urls:
        try:
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            if response.status_code == 200 and len(response.content) > 10000:
                filename = movie.title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                filepath = os.path.join('static/images/posters', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                movie.poster_url = f'/static/images/posters/{filename}'
                print(f'Downloaded: {movie.title} ({len(response.content)} bytes)')
                downloaded = True
                break
            else:
                print(f'Failed {movie.title}: HTTP {response.status_code}, size={len(response.content)}')
        except Exception as e:
            print(f'Error {movie.title}: {e}')
    
    if not downloaded:
        print(f'Could not download real poster for: {movie.title}')

db.session.commit()
print('Done!')

