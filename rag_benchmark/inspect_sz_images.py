import pandas as pd
import os

base_path = r"d:\zWenbo\AI\Work\APItest\rag_benchmark"
f = "深圳博物馆.xlsx"
path = os.path.join(base_path, f)

if os.path.exists(path):
    print(f"--- {f} ---")
    try:
        df = pd.read_excel(path)
        print("Columns:", df.columns.tolist())
        if 'image' in df.columns:
            non_null_images = df['image'].dropna()
            print(f"Total rows: {len(df)}")
            print(f"Non-null images: {len(non_null_images)}")
            if len(non_null_images) > 0:
                print("Sample image values:", non_null_images.head().tolist())
        else:
            print("'image' column not found.")
    except Exception as e:
        print(f"Error reading {f}: {e}")
else:
    print(f"File not found: {path}")
