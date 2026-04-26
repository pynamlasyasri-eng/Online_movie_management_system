import requests
import os
from app import app, db, Movie

app.app_context().push()

more_posters = {
    'Baahubali 2: The Conclusion': 'https://m.media-amazon.com/images/M/MV5BMmM3ODk3NjYtNDNhMy00Y2U0LWIyNDQtN2Q5MGM1YWI4ZGEzXkEyXkFqcGdeQXVyMTQ4NDY5OTYy._V1_.jpg',
    'Kantara': 'https://m.media-amazon.com/images/M/MV5BNmJjNjE5YWQtYjI1ZC00ZmY0LWI1NDMtYjk3Y2JmOGMwZjkwXkEyXkFqcGdeQXVyMTE0MTY2Mzk2._V1_.jpg',
    'Arjun Reddy': 'https://m.media-amazon.com/images/M/MV5BZTY5Y2ZhODAtZTlhOS00NTk5LWJjZmItYWNjM2YxYWNhYjYwXkEyXkFqcGdeQXVyNTgxODY5ODiy._V1_.jpg',
    'Mahanati': 'https://m.media-amazon.com/images/M/MV5BZDg2ZDc3NjctYTJmZS00ZmU1LWIwYjktODk4ZTIyZjYwMjE2XkEyXkFqcGdeQXVyNTgxODY5ODiy._V1_.jpg',
    'Magadheera': 'https://m.media-amazon.com/images/M/MV5BNmMxZTg3NjYtMDY3Ny00MjRkLWFmYzgtMjcxYTBmMWY0ZjA5XkEyXkFqcGdeQXVyNTgxODY5ODiy._V1_.jpg',
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
}

for title, url in more_posters.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200 and len(response.content) > 10000:
                filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                filepath = os.path.join('static/images/posters', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                movie.poster_url = f'/static/images/posters/{filename}'
                print(f'Downloaded: {title} ({len(response.content)} bytes)')
            else:
                print(f'Failed {title}: HTTP {response.status_code}, size={len(response.content)}')
        except Exception as e:
            print(f'Error {title}: {e}')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('Done!')

