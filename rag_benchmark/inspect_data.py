import pandas as pd
import os

base_path = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
files = ["南山博物馆.xlsx", "深圳博物馆.xlsx"]

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        print(f"--- {f} ---")
        try:
            df = pd.read_excel(path, nrows=3)
            print("Columns:", df.columns.tolist())
            print("First row:", df.iloc[0].to_dict())
        except Exception as e:
            print(f"Error reading {f}: {e}")
    else:
        print(f"File not found: {path}")

images_path = os.path.join(base_path, "data", "images")
if os.path.exists(images_path):
    print("\n--- Images in data/images (first 10) ---")
    try:
        images = os.listdir(images_path)
        print(images[:10])
    except Exception as e:
        print(f"Error listing images: {e}")
else:
    print(f"Image directory not found: {images_path}")
