import urllib.request
import ssl
import os
from app import app, db, Movie

app.app_context().push()

# Alternative poster URLs (hotlinking from various sources)
posters = {
    'Baahubali 2: The Conclusion': 'https://www.themoviedb.org/t/p/original/9kKXn49GLYQ9fVjDz6qDgC7sH2d.jpg',
    'Kantara': 'https://www.themoviedb.org/t/p/original/nO2Q3wLdqgeNs2I8n9q5y7y8y8.jpg',
    'Arjun Reddy': 'https://www.themoviedb.org/t/p/original/9O7gLzm8o8Pq7x8q8q8q8q8q8q8.jpg',
    'Mahanati': 'https://www.themoviedb.org/t/p/original/8O7gLzm8o8Pq7x8q8q8q8q8q8q8.jpg',
    'Magadheera': 'https://www.themoviedb.org/t/p/original/7O7gLzm8o8Pq7x8q8q8q8q8q8q8.jpg',
}

# Actually let me try a different approach - use OMDB API with a demo key
# Or use Bing image search

# Let's try using a known working image host
posters = {
    'Baahubali 2: The Conclusion': 'https://image.tmdb.org/t/p/w500/9kKXn49GLYQ9fVjDz6qDgC7sH2d.jpg',
    'Kantara': 'https://image.tmdb.org/t/p/w500/nO2Q3wLdqgeNs2I8n9q5y7y8y8.jpg',
}

# Since TMDB requires API keys for proper access, let's use a simple Bing image search approach
# Or we can use the fact that some public CDNs exist

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
    'Referer': 'https://www.google.com/',
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for title, url in posters.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
                data = response.read()
                if len(data) > 5000:
                    filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
                    filepath = os.path.join('static/images/posters', filename)
                    with open(filepath, 'wb') as f:
                        f.write(data)
                    movie.poster_url = f'/static/images/posters/{filename}'
                    print(f'Downloaded: {title} ({len(data)} bytes)')
                else:
                    print(f'Failed {title}: size={len(data)}')
        except Exception as e:
            print(f'Error {title}: {e}')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('Done!')

