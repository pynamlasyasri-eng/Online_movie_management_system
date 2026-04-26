import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    # IMDB
    'https://m.media-amazon.com/images/M/MV5BNmM2MWQ0NzQtM2QyYS00MjcyLWI1NzctZTU1MzJkNzQ3N2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_.jpg',
    'https://m.media-amazon.com/images/M/MV5BY2Q1ZTAzNzMtMzU5OC00NjNkLWI1ZjctN2Q0NjE5NzVhN2QzXkEyXkFqcGdeQXVyMTI1NDEyNTM5._V1_FMjpg_UX1000_.jpg',
    # TMDB
    'https://image.tmdb.org/t/p/original/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
    'https://image.tmdb.org/t/p/w500/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
    'https://image.tmdb.org/t/p/w780/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
    # Other sources
    'https://assets-in.bmscdn.com/iedb/movies/images/mobile/thumbnail/xlarge/pushpa--the-rise-et00129538-17-11-2021-11-53-29.jpg',
    'https://stat4.bollywoodhungama.in/wp-content/uploads/2021/12/Pushpa-The-Rise-Part-1-English-306x393.jpg',
]

with open('find_pushpa3_results.txt', 'w') as f:
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
            r = urllib.request.urlopen(req, context=ctx, timeout=30)
            data = r.read()
            msg = f'FOUND: {url}\n  Status: {r.status}\n  Size: {len(data)} bytes\n'
            f.write(msg)
            print(msg)
        except Exception as e:
            msg = f'NOT FOUND: {url} - {e}\n'
            f.write(msg)
            print(msg)
