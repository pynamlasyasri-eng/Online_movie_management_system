import urllib.request
import ssl
import sys
import traceback

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    'https://upload.wikimedia.org/wikipedia/en/7/7f/Pushpa_-_The_Rise.jpg',
    'https://upload.wikimedia.org/wikipedia/en/d/d7/RRR_Poster.jpg',
    'https://upload.wikimedia.org/wikipedia/en/5/5f/Baahubali_The_Beginning_poster.jpg',
]

with open('download_results.txt', 'w') as f:
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
            r = urllib.request.urlopen(req, context=ctx, timeout=30)
            data = r.read()
            msg = f'{url}: Status={r.status}, Size={len(data)}\n'
            f.write(msg)
            print(msg)
        except Exception as e:
            msg = f'{url}: ERROR - {str(e)}\n'
            f.write(msg)
            traceback.print_exc(file=f)
            print(msg)
