import requests
import os
from app import app, db, Movie

app.app_context().push()

# Wikimedia Commons direct URLs
posters = {
    'Baahubali 2: The Conclusion': 'https://upload.wikimedia.org/wikipedia/en/f/f9/Baahubali_2_the_Conclusion.jpg',
    'Kantara': 'https://upload.wikimedia.org/wikipedia/en/6/62/Kantara_poster.jpeg',
    'Arjun Reddy': 'https://upload.wikimedia.org/wikipedia/en/2/20/Arjun_Reddy.jpg',
    'Mahanati': 'https://upload.wikimedia.org/wikipedia/en/6/62/Mahanati_poster.jpg',
    'Magadheera': 'https://upload.wikimedia.org/wikipedia/en/1/12/Magadheera_poster.jpg',
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
}

session = requests.Session()

for title, url in posters.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        try:
            response = session.get(url, headers=headers, timeout=30, allow_redirects=True)
            print(f'{title}: HTTP {response.status_code}, size={len(response.content)}, url={response.url}')
            if response.status_code == 200 and len(response.content) > 8000:
                filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                filepath = os.path.join('static/images/posters', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                movie.poster_url = f'/static/images/posters/{filename}'
                print(f'  -> SAVED: {len(response.content)} bytes')
            else:
                print(f'  -> FAILED')
        except Exception as e:
            print(f'  -> ERROR: {e}')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('Done!')

