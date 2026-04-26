import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
    'Referer': 'https://www.themoviedb.org/',
}

urls = [
    'https://image.tmdb.org/t/p/original/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
    'https://image.tmdb.org/t/p/w500/cCYpObQdG5blhDwOF8ZRLH6shFF.jpg',
]

with open('tmdb_results.txt', 'w') as f:
    for url in urls:
        try:
            req = urllib.request.Request(url, headers=headers)
            r = urllib.request.urlopen(req, context=ctx, timeout=30)
            data = r.read()
            msg = f'FOUND: {url}\n  Status: {r.status}\n  Size: {len(data)} bytes\n'
            f.write(msg)
            print(msg)
        except Exception as e:
            msg = f'NOT FOUND: {url} - {e}\n'
            f.write(msg)
            print(msg)
