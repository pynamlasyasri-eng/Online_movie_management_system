from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
from app import app, db, Movie

app.app_context().push()

# Movie data with theme colors
movies_data = {
    'Baahubali 2: The Conclusion': {
        'color1': (139, 69, 19),   # Bronze/Brown
        'color2': (218, 165, 32),  # Golden
        'accent': (255, 215, 0),   # Gold
    },
    'Kantara': {
        'color1': (34, 85, 51),    # Forest green
        'color2': (139, 69, 19),   # Earth brown
        'accent': (255, 140, 0),   # Orange
    },
    'Arjun Reddy': {
        'color1': (139, 0, 0),     # Dark red
        'color2': (255, 69, 0),    # Red-orange
        'accent': (255, 255, 255), # White
    },
    'Mahanati': {
        'color1': (75, 0, 130),    # Indigo
        'color2': (255, 20, 147),  # Deep pink
        'accent': (255, 215, 0),   # Gold
    },
    'Magadheera': {
        'color1': (25, 25, 112),   # Midnight blue
        'color2': (255, 140, 0),   # Dark orange
        'accent': (255, 215, 0),   # Gold
    },
}

def create_poster(title, colors, width=400, height=600):
    """Create a professional movie poster with gradient background"""
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)
    
    # Create gradient background
    for y in range(height):
        ratio = y / height
        r = int(colors['color1'][0] * (1 - ratio) + colors['color2'][0] * ratio)
        g = int(colors['color1'][1] * (1 - ratio) + colors['color2'][1] * ratio)
        b = int(colors['color1'][2] * (1 - ratio) + colors['color2'][2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # Add diagonal lines pattern for texture
    for i in range(-width, height + width, 20):
        draw.line([(i, 0), (i + width, height)], fill=(255, 255, 255, 15))
    
    # Draw film strip border at top and bottom
    border_height = 40
    draw.rectangle([0, 0, width, border_height], fill=(20, 20, 20))
    draw.rectangle([0, height - border_height, width, height], fill=(20, 20, 20))
    
    # Film perforations
    for x in range(10, width, 30):
        draw.rectangle([x, 5, x + 15, 15], fill=(200, 200, 200))
        draw.rectangle([x, height - 35, x + 15, height - 25], fill=(200, 200, 200))
    
    # Add some decorative circles/lines
    draw.ellipse([width//2 - 100, height//3 - 100, width//2 + 100, height//3 + 100], 
                 outline=colors['accent'], width=3)
    draw.ellipse([width//2 - 80, height//3 - 80, width//2 + 80, height//3 + 80], 
                 outline=colors['accent'], width=2)
    
    # Title text - try to load a font, fall back to default
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
        subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except:
        try:
            title_font = ImageFont.truetype("arial.ttf", 32)
            subtitle_font = ImageFont.truetype("arial.ttf", 16)
        except:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
    
    # Calculate text position for centering
    title_upper = title.upper()
    
    # Draw title with shadow effect
    text_y = height // 2 + 50
    
    # Shadow
    draw.text((width//2 + 2, text_y + 2), title_upper, fill=(0, 0, 0), 
              font=title_font, anchor="mm")
    
    # Main title
    draw.text((width//2, text_y), title_upper, fill=colors['accent'], 
              font=title_font, anchor="mm")
    
    # Add "NOW SHOWING" banner
    banner_y = height - 120
    draw.rectangle([width//4, banner_y, width*3//4, banner_y + 30], 
                   fill=colors['accent'])
    draw.text((width//2, banner_y + 15), "NOW SHOWING", fill=(0, 0, 0), 
              font=subtitle_font, anchor="mm")
    
    # Add a star rating visual
    star_y = height // 2 + 100
    for i in range(5):
        x_pos = width//2 - 60 + i * 30
        draw.text((x_pos, star_y), "★", fill=colors['accent'], font=subtitle_font)
    
    return img

# Update posters for movies that need them
for title, colors in movies_data.items():
    movie = Movie.query.filter_by(title=title).first()
    if movie:
        filename = title.lower().replace(' ', '_').replace(':', '') + '.jpg'
        filepath = os.path.join('static/images/posters', filename)
        
        img = create_poster(title, colors)
        img.save(filepath, 'JPEG', quality=90)
        
        movie.poster_url = f'/static/images/posters/{filename}'
        size = os.path.getsize(filepath)
        print(f'Created poster for {title}: {size} bytes')

db.session.commit()
print('Done!')

