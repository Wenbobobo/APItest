import pandas as pd
import requests
import os
import json
from concurrent.futures import ThreadPoolExecutor

# Configuration
EXCEL_FILE = "rag_benchmark/南山博物馆.xlsx"
IMAGE_DIR = "rag_benchmark/data/images"
OUTPUT_JSON = "rag_benchmark/data/artifacts.json"

# Ensure directories exist
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs("rag_benchmark/data", exist_ok=True)

def download_image(url, save_path):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
    return False

def process_data():
    print(f"Reading {EXCEL_FILE}...")
    try:
        df = pd.read_excel(EXCEL_FILE)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    artifacts = []
    
    # Inspect columns to find relevant ones
    print("Columns found:", df.columns.tolist())
    
    # Explicit mapping based on known columns
    name_col = 'name'
    desc_col = 'introduction'
    img_col = 'image_url'

    print(f"Using columns: Name='{name_col}', Desc='{desc_col}', Image='{img_col}'")

    tasks = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        for index, row in df.iterrows():
            name = str(row[name_col]).strip()
            desc = str(row[desc_col]).strip() if desc_col else ""
            img_url = str(row[img_col]).strip() if img_col else ""
            
            if not name or name == "nan":
                continue
                
            artifact = {
                "id": index,
                "name": name,
                "description": desc,
                "original_image_url": img_url,
                "local_image_path": None
            }
            
            if img_url and img_url.startswith("http"):
                ext = os.path.splitext(img_url)[-1]
                if not ext or len(ext) > 5:
                    ext = ".jpg" # Default extension
                filename = f"{index}_{name[:10].replace(' ', '_').replace('/', '_')}{ext}"
                local_path = os.path.join(IMAGE_DIR, filename)
                artifact["local_image_path"] = local_path
                tasks.append(executor.submit(download_image, img_url, local_path))
            
            artifacts.append(artifact)
            
    # Wait for downloads
    print(f"Downloading {len(tasks)} images...")
    for task in tasks:
        task.result()
        
    # Save to JSON
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(artifacts, f, indent=2, ensure_ascii=False)
        
    print(f"Processed {len(artifacts)} artifacts. Saved to {OUTPUT_JSON}")

if __name__ == "__main__":
    process_data()
