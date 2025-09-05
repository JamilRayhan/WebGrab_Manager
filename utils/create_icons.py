#!/usr/bin/env python3
"""
Simple icon generator for IDM
Creates basic icons using PIL (Python Imaging Library)
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_simple_icons():
    icon_dir = os.path.join(os.path.dirname(__file__), 'icons')
    os.makedirs(icon_dir, exist_ok=True)
    
    # Create main IDM icon (256x256 for high DPI)
    img = Image.new('RGBA', (256, 256), (52, 152, 219, 255))  # Blue background
    draw = ImageDraw.Draw(img)
    
    # Draw download arrow - much larger
    draw.line([(128, 40), (128, 160)], fill='white', width=16)
    draw.polygon([(90, 120), (128, 180), (166, 120)], fill='white')
    
    # Add text
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
    except:
        font = ImageFont.load_default()
    
    draw.text((128, 200), 'IDM', fill='white', font=font, anchor='mm')
    
    img.save(os.path.join(icon_dir, 'idm_icon.png'))
    print("Created idm_icon.png")
    
    # Create button icons (48x48)
    button_icons = {
        'download.png': ('⬇', (52, 152, 219)),
        'pause.png': ('⏸', (241, 196, 15)),
        'play.png': ('▶', (39, 174, 96)),
        'stop.png': ('⏹', (231, 76, 60)),
        'folder.png': ('📁', (155, 89, 182))
    }
    
    for filename, (symbol, color) in button_icons.items():
        img = Image.new('RGBA', (48, 48), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
        except:
            font = ImageFont.load_default()
        
        # Create colored background circle
        draw.ellipse([4, 4, 44, 44], fill=color)
        
        # Draw symbol in white
        draw.text((24, 24), symbol, fill='white', font=font, anchor='mm')
        img.save(os.path.join(icon_dir, filename))
        print(f"Created {filename}")
    
    # Create status icons (32x32)
    status_icons = {
        'success.png': ('✓', (39, 174, 96)),
        'error.png': ('✗', (231, 76, 60)),
        'info.png': ('i', (52, 152, 219))
    }
    
    for filename, (symbol, color) in status_icons.items():
        img = Image.new('RGBA', (32, 32), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
        except:
            font = ImageFont.load_default()
        
        # Create colored background circle
        draw.ellipse([2, 2, 30, 30], fill=color)
        
        # Draw symbol in white
        draw.text((16, 16), symbol, fill='white', font=font, anchor='mm')
        img.save(os.path.join(icon_dir, filename))
        print(f"Created {filename}")

if __name__ == '__main__':
    try:
        create_simple_icons()
        print("\nIcons created successfully!")
        print("Note: For better icons, consider using professional design tools or free icon websites.")
    except ImportError:
        print("PIL (Pillow) not found. Install it with: pip install Pillow")
    except Exception as e:
        print(f"Error creating icons: {e}")
