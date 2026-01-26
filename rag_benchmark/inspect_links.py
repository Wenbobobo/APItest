from openpyxl import load_workbook
import pandas as pd
import os

base_dir = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
sz_file = os.path.join(base_dir, "深圳博物馆.xlsx")
ns_file = os.path.join(base_dir, "南山博物馆.xlsx")
img_dir = os.path.join(base_dir, "data", "images")

print("--- Shenzhen Hyperlinks Check ---")
try:
    wb = load_workbook(sz_file)
    ws = wb.active
    # Check hyperlinks
    hyperlinks_found = 0
    # Also just check specific image column index (assuming 1, i.e., B)
    # But iter_rows is safer
    count = 0
    for row in ws.iter_rows():
        for cell in row:
            if cell.hyperlink:
                print(f"Hyperlink found at {cell.coordinate}: {cell.hyperlink.target}")
                hyperlinks_found += 1
            # Check comments too?
            if cell.comment:
                print(f"Comment at {cell.coordinate}: {cell.comment.text}")
        count += 1
        if count > 20: break # Just check first 20 rows
    print(f"Total hyperlinks found in first 20 rows: {hyperlinks_found}")
    
    # Check if there's a hidden sheet
    print(f"All sheets: {wb.sheetnames}")
    for sheet in wb.sheetnames:
        s = wb[sheet]
        if s.sheet_state == 'hidden':
             print(f"Hidden sheet found: {sheet}")

except Exception as e:
    print("Error SZ:", e)

print("\n--- Nanshan Integrity Check ---")
try:
    images = os.listdir(img_dir)
    print(f"Total images: {len(images)}")
    small_files = []
    for img in images:
        path = os.path.join(img_dir, img)
        size = os.path.getsize(path)
        if size < 2048: # Less than 2KB
            small_files.append((img, size))
    
    if small_files:
        print("Found Small/Empty Images:", small_files)
    else:
        print("All images > 2KB.")
        
    df_ns = pd.read_excel(ns_file)
    # Check which rows have no image URL
    missing_url = df_ns[df_ns['image_url'].isna() | (df_ns['image_url'].astype(str).str.strip() == '')]
    print(f"Rows without URL: {len(missing_url)}")
    if not missing_url.empty:
        print(missing_url['name'].tolist())

    # Check for rows with URL but no image file
    missing_file = 0
    for idx, row in df_ns.iterrows():
        url = str(row['image_url'])
        if url and url != 'nan':
            # Simplified match
            prefix = f"{idx}_"
            match = any(f.startswith(prefix) for f in images)
            if not match:
                print(f"Missing file for idx {idx}: {row['name']}")
                missing_file += 1
    print(f"Rows with URL but no file: {missing_file}")

except Exception as e:
    print("Error NS:", e)
