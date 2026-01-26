import pandas as pd
import os
import openpyxl
import requests

base_dir = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
sz_file = os.path.join(base_dir, "深圳博物馆.xlsx")
ns_file = os.path.join(base_dir, "南山博物馆.xlsx")
img_dir = os.path.join(base_dir, "data", "images")

print("--- Checking Shenzhen Museum ---")
try:
    df_sz = pd.read_excel(sz_file)
    print("Columns:", df_sz.columns.tolist())
    print("Image column content (first 5 raw):")
    print(df_sz['image'].head(5))
    print("Any non-null 'image' cell check via pandas:", df_sz['image'].notna().any())
    
    print("checking for embedded images with openpyxl...")
    wb = openpyxl.load_workbook(sz_file)
    ws = wb.active
    # Accessing internal _images list if standard API doesn't expose them easily
    # Depending on openpyxl version, might be ws.images or ws._images
    images = getattr(ws, '_images', [])
    print(f"Embedded images count (approx): {len(images)}")
    
    if images:
        print("First image info:", images[0])
        # Try to map image to row?
        # Images usually have .anchor which tells the cell
        anchor = images[0].anchor
        # print("Anchor type:", type(anchor))
        # Simple check: do we have enough images for the rows?
        print(f"Rows in sheet: {ws.max_row}")

except Exception as e:
    print("Error reading SZ:", e)

print("\n--- Checking Nanshan Museum ---")
try:
    df_ns = pd.read_excel(ns_file)
    existing_imgs = os.listdir(img_dir)
    print(f"Total existing images in dir: {len(existing_imgs)}")
    
    missing_count = 0
    for idx, row in df_ns.iterrows():
        # Logic: we want to download if missing.
        # Check if we have a match
        prefix = f"{idx}_"
        match = any(f.startswith(prefix) for f in existing_imgs)
        if not match:
            url = str(row.get('image_url', ''))
            if url and url.startswith('http'):
                missing_count += 1
            else:
                 pass # No URL anyway
                 
    print(f"Nanshan items with URL but MISSING local file: {missing_count}")

except Exception as e:
    print("Error reading NS:", e)
