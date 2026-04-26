import requests
import os
from app import app, db, Movie

app.app_context().push()

# Real poster URLs from Wikipedia/IMDb
poster_urls = {
    'Baahubali: The Beginning': 'https://upload.wikimedia.org/wikipedia/en/5/5f/Baahubali_The_Beginning_poster.jpg',
    'Baahubali 2: The Conclusion': 'https://upload.wikimedia.org/wikipedia/en/f/f9/Baahubali_the_Conclusion.jpg',
    'RRR': 'https://upload.wikimedia.org/wikipedia/en/d/d7/RRR_Poster.jpg',
    'Pushpa: The Rise': 'https://upload.wikimedia.org/wikipedia/en/7/75/Pushpa_-_The_Rise_%282021_film%29.jpg',
    'Kantara': 'https://upload.wikimedia.org/wikipedia/en/6/62/Kantara_film_poster.jpg',
    'Arjun Reddy': 'https://upload.wikimedia.org/wikipedia/en/2/2d/Arjun_Reddy.jpg',
    'Mahanati': 'https://upload.wikimedia.org/wikipedia/en/6/6f/Mahanati_poster.jpg',
    'Magadheera': 'https://upload.wikimedia.org/wikipedia/en/1/15/Magadheera_poster.jpg'
}

os.makedirs('static/images/posters', exist_ok=True)

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

for movie in Movie.query.all():
    url = poster_urls.get(movie.title)
    if url:
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                filename = movie.title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                filepath = os.path.join('static/images/posters', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                movie.poster_url = f'/static/images/posters/{filename}'
                print(f'Downloaded real poster for: {movie.title} ({len(response.content)} bytes)')
            else:
                print(f'Failed to download {movie.title}: HTTP {response.status_code}')
        except Exception as e:
            print(f'Error downloading {movie.title}: {e}')

db.session.commit()
print('Real poster download complete!')

