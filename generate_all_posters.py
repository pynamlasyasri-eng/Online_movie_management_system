from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
from app import app, db, Movie

app.app_context().push()

# All 8 movies with unique theme colors and design elements
movies_data = {
    'Baahubali: The Beginning': {
        'colors': [(25, 25, 112), (218, 165, 32)],  # Midnight blue to gold
        'accent': (255, 215, 0),
        'year': '2015',
        'icon': 'crown'
    },
    'Baahubali 2: The Conclusion': {
        'colors': [(139, 69, 19), (218, 165, 32)],  # Bronze to gold
        'accent': (255, 215, 0),
        'year': '2017',
        'icon': 'crown'
    },
    'RRR': {
        'colors': [(139, 0, 0), (255, 69, 0)],  # Deep red to red-orange
        'accent': (255, 255, 255),
        'year': '2022',
        'icon': 'fire'
    },
    'Pushpa: The Rise': {
        'colors': [(34, 85, 51), (255, 140, 0)],  # Forest green to orange
        'accent': (255, 215, 0),
        'year': '2021',
        'icon': 'leaf'
    },
    'Kantara': {
        'colors': [(34, 85, 51), (101, 67, 33)],  # Forest green to earth brown
        'accent': (255, 140, 0),
        'year': '2022',
        'icon': 'tree'
    },
    'Arjun Reddy': {
        'colors': [(139, 0, 0), (70, 0, 0)],  # Dark red to deeper red
        'accent': (255, 255, 255),
        'year': '2017',
        'icon': 'heart'
    },
    'Mahanati': {
        'colors': [(75, 0, 130), (255, 20, 147)],  # Indigo to deep pink
        'accent': (255, 215, 0),
        'year': '2018',
        'icon': 'star'
    },
    'Magadheera': {
        'colors': [(25, 25, 112), (255, 140, 0)],  # Midnight blue to dark orange
        'accent': (255, 215, 0),
        'year': '2009',
        'icon': 'horse'
    },
}

def hexagon(draw, center, size, fill, outline=None, width=1):
    """Draw a hexagon"""
    import math
    points = []
    for i in range(6):
        angle = math.pi / 3 * i - math.pi / 6
        x = center[0] + size * math.cos(angle)
        y = center[1] + size * math.sin(angle)
        points.append((x, y))
    draw.polygon(points, fill=fill, outline=outline)

def draw_icon(draw, icon_type, center, size, color):
    """Draw simple iconic shapes"""
    cx, cy = center
    if icon_type == 'crown':
        # Crown shape
        points = [(cx-size, cy+size//2), (cx-size//2, cy-size), (cx, cy-size//2), 
                  (cx+size//2, cy-size), (cx+size, cy+size//2)]
        draw.polygon(points, fill=color)
        draw.rectangle([cx-size, cy+size//2, cx+size, cy+size], fill=color)
    elif icon_type == 'fire':
        # Flame shape
        points = [(cx, cy-size), (cx+size//2, cy), (cx+size//3, cy+size//2),
                  (cx-size//3, cy+size//2), (cx-size//2, cy)]
        draw.polygon(points, fill=color)
    elif icon_type == 'star':
        # Star shape
        import math
        points = []
        for i in range(10):
            angle = math.pi / 5 * i - math.pi / 2
            r = size if i % 2 == 0 else size // 2
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            points.append((x, y))
        draw.polygon(points, fill=color)
    elif icon_type == 'heart':
        # Heart approximation with circles and triangle
        draw.ellipse([cx-size//2, cy-size//2, cx, cy], fill=color)
        draw.ellipse([cx, cy-size//2, cx+size//2, cy], fill=color)
        points = [(cx-size//2, cy), (cx+size//2, cy), (cx, cy+size)]
        draw.polygon(points, fill=color)
    else:
        # Circle with cross for other icons
        draw.ellipse([cx-size, cy-size, cx+size, cy+size], outline=color, width=3)
        draw.line([(cx, cy-size), (cx, cy+size)], fill=color, width=2)
        draw.line([(cx-size, cy), (cx+size, cy)], fill=color, width=2)

def create_poster(title, data, width=400, height=600):
    """Create a professional movie poster with unique design for each movie"""
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)
    
    c1, c2 = data['colors']
    
    # Create rich gradient background
    for y in range(height):
        ratio = y / height
        r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
        g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
        b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # Add subtle noise texture
    import random
    random.seed(hash(title) % 10000)
    for _ in range(3000):
        x = random.randint(0, width-1)
        y = random.randint(0, height-1)
        alpha = random.randint(10, 40)
        draw.point((x, y), fill=(255, 255, 255, alpha))
    
    # Film strip borders
    border_h = 35
    draw.rectangle([0, 0, width, border_h], fill=(15, 15, 15))
    draw.rectangle([0, height-border_h, width, height], fill=(15, 15, 15))
    
    # Film perforations
    perf_w, perf_h = 12, 10
    for x in range(15, width, 25):
        draw.rectangle([x, 8, x+perf_w, 8+perf_h], fill=(180, 180, 180))
        draw.rectangle([x, height-border_h+8, x+perf_w, height-border_h+8+perf_h], fill=(180, 180, 180))
    
    # Central decorative element - large icon
    icon_y = height // 3
    draw_icon(draw, data['icon'], (width//2, icon_y), 60, (*data['accent'], 80))
    
    # Decorative rings around icon
    draw.ellipse([width//2-90, icon_y-90, width//2+90, icon_y+90], 
                 outline=data['accent'], width=2)
    draw.ellipse([width//2-75, icon_y-75, width//2+75, icon_y+75], 
                 outline=data['accent'], width=1)
    
    # Horizontal accent lines
    line_y = icon_y + 100
    draw.line([(50, line_y), (width-50, line_y)], fill=data['accent'], width=2)
    draw.line([(80, line_y+8), (width-80, line_y+8)], fill=data['accent'], width=1)
    
    # Movie title
    try:
        title_font = ImageFont.truetype("arial.ttf", 30)
        year_font = ImageFont.truetype("arial.ttf", 18)
        small_font = ImageFont.truetype("arial.ttf", 14)
    except:
        title_font = ImageFont.load_default()
        year_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Title positioning and wrapping
    title_upper = title.upper()
    text_y = height // 2 + 30
    
    # Title shadow
    draw.text((width//2+2, text_y+2), title_upper, fill=(0, 0, 0), 
              font=title_font, anchor="mm")
    # Main title
    draw.text((width//2, text_y), title_upper, fill=data['accent'], 
              font=title_font, anchor="mm")
    
    # Year badge
    year_y = text_y + 45
    year_w = 60
    draw.rounded_rectangle([width//2-year_w//2, year_y-12, width//2+year_w//2, year_y+12], 
                           radius=5, fill=data['accent'])
    draw.text((width//2, year_y), data['year'], fill=(0, 0, 0), 
              font=year_font, anchor="mm")
    
    # Star rating at bottom
    star_y = height - 90
    for i in range(5):
        x_pos = width//2 - 50 + i * 25
        draw.text((x_pos, star_y), "★", fill=data['accent'], font=year_font)
    
    # "TELUGU CINEMA" text
    draw.text((width//2, height-55), "TELUGU CINEMA", fill=(200, 200, 200), 
              font=small_font, anchor="mm")
    
    return img

# Generate posters for ALL movies
for title, data in movies_data.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
        filepath = os.path.join('static/images/posters', filename)
        
        img = create_poster(title, data)
        img.save(filepath, 'JPEG', quality=95)
        
        movie.poster_url = f'/static/images/posters/{filename}'
        size = os.path.getsize(filepath)
        print(f'Created poster for {title}: {size} bytes')
    else:
        print(f'Movie not found: {title}')

db.session.commit()
print('All posters generated successfully!')

