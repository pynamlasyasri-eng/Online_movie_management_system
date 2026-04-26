import urllib.request
import ssl
import sys

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_The_Rise.jpg',
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_-_The_Rise_-_Part_01.jpg',
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_The_Rise_Part_1.jpg',
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_-_The_Rise_-_Part_1.jpg',
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_The_Rise_Part_One.jpg',
]

with open('find_pushpa_results.txt', 'w') as f:
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
            r = urllib.request.urlopen(req, context=ctx, timeout=30)
            data = r.read()
            msg = f'FOUND: {url}\n  Status: {r.status}\n  Size: {len(data)} bytes\n'
            f.write(msg)
            print(msg)
            break
        except Exception as e:
            msg = f'NOT FOUND: {url} - {e}\n'
            f.write(msg)
            print(msg)
