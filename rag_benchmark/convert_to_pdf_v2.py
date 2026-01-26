import pandas as pd
import os
import requests
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as PlatypusImage, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm

# Configuration
BASE_DIR = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
IMAGE_DIR = os.path.join(BASE_DIR, "data", "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "pdfs")
NANSHAN_FILE = os.path.join(BASE_DIR, "南山博物馆.xlsx")
SHENZHEN_FILE = os.path.join(BASE_DIR, "深圳博物馆.xlsx")

# Font Configuration
FONT_NAME = "ChineseFont"
FONT_PATHS = [
    r"C:\Windows\Fonts\msyh.ttf",  # Microsoft YaHei
    r"C:\Windows\Fonts\simhei.ttf", # SimHei
    r"C:\Windows\Fonts\simsun.ttc", # SimSun
]

def register_chinese_font():
    """Registers a Chinese font."""
    for font_path in FONT_PATHS:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont(FONT_NAME, font_path))
                print(f"Registered font: {font_path}")
                return True
            except Exception as e:
                print(f"Failed to register {font_path}: {e}")
    print("Warning: No suitable Chinese font found.")
    return False

def download_image(url, save_path):
    """Downloads an image from a URL."""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
    return False

def get_image_path(row, index, museum_type):
    """
    Determines the local image path.
    For Nanshan: URL in 'image_url' -> download if missing. Match logic: {index}_*.jpg
    For Shenzhen: No URL. match logic: {name}.jpg (user provided) or {index}_*.jpg if standardized.
    """
    
    # Check if we have an existing local match first (fuzzy)
    existing_images = os.listdir(IMAGE_DIR)
    
    # 1. Try Prefix Match (Only for Nanshan as their format is known: index_Name)
    if museum_type == 'Nanshan':
        prefix = f"{index}_"
        for img_file in existing_images:
            if img_file.startswith(prefix):
                return os.path.join(IMAGE_DIR, img_file)
            
    # 2. Try Exact Name Match (useful for manually added Shenzhen images)
    name = str(row['name']).strip()
    safe_name = name.replace('/', '_').replace('\\', '_').replace(':', '_')
    possible_names = [f"{safe_name}.jpg", f"{safe_name}.png", f"{name}.jpg", f"{name}.png"]
    for fname in possible_names:
        full_path = os.path.join(IMAGE_DIR, fname)
        if os.path.exists(full_path):
            return full_path

    # 3. Nanshan Specific: Download if missing
    if museum_type == 'Nanshan':
        url = str(row.get('image_url', ''))
        if url and url.startswith('http'):
            # Construct a filename
            ext = os.path.splitext(url)[-1]
            if not ext or len(ext) > 5: ext = ".jpg"
            
            # Format: index_Name.ext (keep consistent with process_data.py style if possible, or just simple)
            # process_data.py used: f"{index}_{name[:10]...}{ext}"
            # We will use simple safer format now
            filename = f"{index}_{safe_name}{ext}"
            save_path = os.path.join(IMAGE_DIR, filename)
            
            print(f"Downloading image for {name}...")
            if download_image(url, save_path):
                return save_path

    return None

def create_pdf(output_path, title, content, image_path=None):
    """Creates a PDF using Platypus."""
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    
    styles = getSampleStyleSheet()
    
    # Custom Titles
    title_style = ParagraphStyle(
        'ChineseTitle',
        parent=styles['Heading1'],
        fontName=FONT_NAME,
        fontSize=18,
        spaceAfter=1*cm,
        alignment=1 # Center
    )
    
    # Custom XML Body
    body_style = ParagraphStyle(
        'ChineseBody',
        parent=styles['Normal'],
        fontName=FONT_NAME,
        fontSize=12,
        leading=18, # Line height
        spaceAfter=0.5*cm,
        firstLineIndent=24 # Indent
    )
    
    story = []
    
    # Title
    story.append(Paragraph(title, title_style))
    
    # Image
    if image_path and os.path.exists(image_path):
        try:
            img = PlatypusImage(image_path)
            
            # Smart Scaling
            page_width = A4[0] - 4*cm
            img_width = img.drawWidth
            img_height = img.drawHeight
            
            # Scale down if too wide
            if img_width > page_width:
                img_height = img_height * (page_width / img_width)
                img_width = page_width
                
            # Scale down if too tall (max 12cm height for aesthetics)
            max_height = 12 * cm
            if img_height > max_height:
                img_width = img_width * (max_height / img_height)
                img_height = max_height
                
            img.drawHeight = img_height
            img.drawWidth = img_width
            
            story.append(img)
            story.append(Spacer(1, 1*cm))
        except Exception as e:
            print(f"Error checking image {image_path}: {e}")
            
    # Content
    # Replace newlines with <br/> for ReportLab
    lines = str(content).split('\n')
    for line in lines:
        if line.strip():
            story.append(Paragraph(line.strip(), body_style))
            
    doc.build(story)

def process_museum(file_path, museum_name, mapped_columns=None):
    print(f"Processing {museum_name}...")
    output_subdir = os.path.join(OUTPUT_DIR, museum_name)
    os.makedirs(output_subdir, exist_ok=True)
    
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return

    count = 0
    for index, row in df.iterrows():
        name = str(row.get('name', '')).strip()
        intro = str(row.get('introduction', '')).strip()
        
        if not name or name == 'nan':
            continue
            
        safe_name = name.replace('/', '_').replace('\\', '_').replace(':', '_')
        pdf_path = os.path.join(output_subdir, f"{safe_name}.pdf")
        
        # Get Image Path
        image_path = get_image_path(row, index, 'Nanshan' if '南山' in museum_name else 'Shenzhen')
        
        # Create PDF
        try:
            create_pdf(pdf_path, name, intro, image_path)
            count += 1
        except Exception as e:
            print(f"Failed to create PDF for {name}: {e}")

        if index % 5 == 0:
            print(f"Processed {index+1} items...")
            
    print(f"Completed {museum_name}: {count} PDFs created.")

def main():
    if not register_chinese_font():
        return
        
    process_museum(NANSHAN_FILE, "南山博物馆")
    process_museum(SHENZHEN_FILE, "深圳博物馆")
    print("All conversions finished.")

if __name__ == "__main__":
    main()
