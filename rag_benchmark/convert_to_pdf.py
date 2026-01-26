import pandas as pd
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import utils
from reportlab.lib.units import cm

# Configuration
BASE_DIR = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
IMAGE_DIR = os.path.join(BASE_DIR, "data", "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "pdfs")
NANSHAN_FILE = os.path.join(BASE_DIR, "南山博物馆.xlsx")
SHENZHEN_FILE = os.path.join(BASE_DIR, "深圳博物馆.xlsx")

# Font Configuration
FONT_NAME = "ChineseFont"
# Try common Windows Chinese fonts
FONT_PATHS = [
    r"C:\Windows\Fonts\msyh.ttf",  # Microsoft YaHei
    r"C:\Windows\Fonts\simhei.ttf", # SimHei
    r"C:\Windows\Fonts\simsun.ttc", # SimSun
]

def register_chinese_font():
    """Registers a Chinese font for ReportLab."""
    for font_path in FONT_PATHS:
        if os.path.exists(font_path):
            try:
                if font_path.endswith('.ttc'):
                    # For TTC, we might need a specific index, but TTFont usually handles ttf. 
                    # ReportLab verified support for some TTC but safest is TTF.
                    # skipping .ttc for simplicity if .ttf is available, or try handling it.
                    pass 
                pdfmetrics.registerFont(TTFont(FONT_NAME, font_path))
                print(f"Registered font: {font_path}")
                return True
            except Exception as e:
                print(f"Failed to register {font_path}: {e}")
    print("Warning: No suitable Chinese font found. PDFs might not render Chinese characters correctly.")
    return False

def draw_text(c, text, x, y, width, font_name, font_size, line_height=1.5):
    """Draws text with automatic line wrapping."""
    from reportlab.lib.colors import black
    c.setFont(font_name, font_size)
    c.setFillColor(black)
    
    if not text or str(text) == 'nan':
        return y

    words = str(text).split('\n')
    
    current_y = y
    
    for paragraph in words:
        # Simple character-based wrapping for Chinese
        current_line = ""
        for char in paragraph:
            if c.stringWidth(current_line + char, font_name, font_size) < width:
                current_line += char
            else:
                c.drawString(x, current_y, current_line)
                current_y -= font_size * line_height
                current_line = char
                if current_y < 2 * cm: # New page if running out of space
                    c.showPage()
                    c.setFont(font_name, font_size)
                    current_y = A4[1] - 2 * cm
        
        if current_line:
            c.drawString(x, current_y, current_line)
            current_y -= font_size * line_height
        
        # Extra space between paragraphs
        current_y -= font_size * 0.5
        
    return current_y

def create_pdf(output_path, title, content, image_path=None):
    """Creates a single PDF file."""
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    margin = 2 * cm
    usable_width = width - 2 * margin
    
    y = height - margin
    
    # Title
    c.setFont(FONT_NAME, 16)
    c.drawCentredString(width / 2, y, title)
    y -= 1.5 * cm
    
    # Image
    if image_path and os.path.exists(image_path):
        try:
            img = utils.ImageReader(image_path)
            img_width, img_height = img.getSize()
            aspect = img_height / float(img_width)
            
            display_width = min(usable_width, 10 * cm) # Max width 10cm
            display_height = display_width * aspect
            
            # Ensure image fits in remaining page height (approx check)
            if y - display_height < 5 * cm:
                 c.showPage()
                 y = height - margin
            
            x_img = (width - display_width) / 2
            c.drawImage(image_path, x_img, y - display_height, width=display_width, height=display_height)
            y -= (display_height + 1 * cm)
        except Exception as e:
            print(f"Error adding image {image_path}: {e}")
            
    # Content
    y = draw_text(c, content, margin, y, usable_width, FONT_NAME, 12)
    
    c.save()

def process_nanshan():
    print("Processing Nanshan Museum...")
    output_subdir = os.path.join(OUTPUT_DIR, "南山博物馆")
    os.makedirs(output_subdir, exist_ok=True)
    
    try:
        df = pd.read_excel(NANSHAN_FILE)
    except Exception as e:
        print(f"Error reading {NANSHAN_FILE}: {e}")
        return

    # Using similar logic to process_data.py to find images
    # Image matching logic: index_name_prefix.jpg
    # BUT process_data.py downloads them with index prefix. 
    # Let's list available images to map them correctly or assume indices match if row order preserved.
    # Actually, process_data.py names files as: f"{index}_{name[:10]...}.jpg"
    # We should iterate and try to find the matching file for each row index.
    
    existing_images = os.listdir(IMAGE_DIR)
    
    for index, row in df.iterrows():
        name = str(row['name']).strip()
        intro = str(row['introduction']).strip()
        
        if not name or name == 'nan':
            continue
            
        safe_name = name.replace('/', '_').replace('\\', '_').replace(':', '_')
        pdf_path = os.path.join(output_subdir, f"{safe_name}.pdf")
        
        # Find image
        image_path = None
        # Naive matching based on index prefix
        prefix = f"{index}_"
        for img_file in existing_images:
            if img_file.startswith(prefix):
                 image_path = os.path.join(IMAGE_DIR, img_file)
                 break
        
        create_pdf(pdf_path, name, intro, image_path)
        if index % 10 == 0:
            print(f"Processed {index+1} items...")

def process_shenzhen():
    print("Processing Shenzhen Museum...")
    output_subdir = os.path.join(OUTPUT_DIR, "深圳博物馆")
    os.makedirs(output_subdir, exist_ok=True)
    
    try:
        df = pd.read_excel(SHENZHEN_FILE)
    except Exception as e:
        print(f"Error reading {SHENZHEN_FILE}: {e}")
        return

    for index, row in df.iterrows():
        name = str(row['name']).strip()
        intro = str(row['introduction']).strip() # Column name might be 'introduction' or parsed differently
        
        # Fallback if specific column names differ, but user verified 'name' and 'introduction' exist
        
        if not name or name == 'nan':
            continue
            
        safe_name = name.replace('/', '_').replace('\\', '_').replace(':', '_')
        pdf_path = os.path.join(output_subdir, f"{safe_name}.pdf")
        
        create_pdf(pdf_path, name, intro, image_path=None)
        if index % 10 == 0:
            print(f"Processed {index+1} items...")

def main():
    if not register_chinese_font():
        return

    process_nanshan()
    process_shenzhen()
    print("All done!")

if __name__ == "__main__":
    main()
