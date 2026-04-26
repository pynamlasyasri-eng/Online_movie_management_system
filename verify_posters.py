from PIL import Image
import os

poster_dir = 'static/images/posters'

print("Poster Analysis:")
print("=" * 60)
for f in sorted(os.listdir(poster_dir)):
    if f.endswith('.jpg'):
        filepath = os.path.join(poster_dir, f)
        size = os.path.getsize(filepath)
        try:
            with Image.open(filepath) as img:
                mode = img.mode
                width, height = img.size
                # Check if it's a generated poster (400x600) or downloaded
                is_generated = (width == 400 and height == 600)
                source = "GENERATED" if is_generated else "DOWNLOADED"
                print(f"{f}: {size:,} bytes, {width}x{height}, {source}")
        except Exception as e:
            print(f"{f}: {size:,} bytes, ERROR: {e}")
