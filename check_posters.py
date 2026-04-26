import os

for f in os.listdir('static/images/posters'):
    if f.endswith('.jpg'):
        size = os.path.getsize(f'static/images/posters/{f}')
        with open(f'static/images/posters/{f}', 'rb') as file:
            header = file.read(20)
        is_jpeg = header[:2] == b'\xff\xd8'
        print(f'{f}: {size} bytes, JPEG={is_jpeg}')

