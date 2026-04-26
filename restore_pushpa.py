import urllib.request
import ssl
import os
from app import app, db, Movie

app.app_context().push()

# Try alternative image sources for Pushpa
urls = [
    'https://m.media-amazon.com/images/M/MV5BNmM2MWQ0NzQtM2QyYS00MjcyLWI1NzctZTU1MzJkNzQ3N2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_.jpg',
    'https://m.media-amazon.com/images/M/MV5BY2Q1ZTAzNzMtMzU5OC00NjNkLWI1ZjctN2Q0NjE5NzVhN2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_FMjpg_UX1000_.jpg',
    'https://assets-in.bmscdn.com/iedb/movies/images/mobile/thumbnail/xlarge/pushpa--the-rise-et00129538-17-11-2021-11-53-29.jpg',
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

movie = Movie.query.filter_by(title='Pushpa: The Rise').first()
if movie:
    for url in urls:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
                data = response.read()
                print(f'URL: {url}')
                print(f'  Status: {response.status}')
                print(f'  Size: {len(data)} bytes')
                print(f'  Content-Type: {response.headers.get("Content-Type")}')
                
                if len(data) > 20000 and response.status == 200:
                    filepath = 'static/images/posters/pushpa_the_rise.jpg'
                    with open(filepath, 'wb') as f:
                        f.write(data)
                    movie.poster_url = '/static/images/posters/pushpa_the_rise.jpg'
                    print(f'  >>> SUCCESS! Restored Pushpa poster')
                    break
                else:
                    print(f'  >>> Failed (too small or bad status)')
        except Exception as e:
            print(f'  >>> Error: {e}')
    else:
        print('All sources failed for Pushpa')
else:
    print('Pushpa movie not found')

db.session.commit()
print('Done!')
