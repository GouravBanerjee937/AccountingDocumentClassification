import os
import glob
import numpy as np
import pandas as pd
import easyocr
import ssl
from PIL import Image
from pdf2image import convert_from_path

# Mac SSL Fix for easyocr downloading models
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

print("⏳ Initializing EasyOCR...")
reader = easyocr.Reader(['en'])

def get_ocr_data(img):
    results = reader.readtext(np.array(img))
    words = []
    for (bbox, text, prob) in results:
        words.append(text)
    return words

target_folder = "Dataset/EasyOCRExtractor"

if not os.path.exists(target_folder):
    os.makedirs(target_folder)
    print(f"Created '{target_folder}' directory. Please add files to it and run again.")
    exit(0)

print(f"📂 Scanning folder: {target_folder}...\n")

final_results = []

for filename in sorted(os.listdir(target_folder)):
    file_path = os.path.join(target_folder, filename)
    if filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg', '.tif')):
        print(f"  [Processing] {filename}...")
        try:
            if filename.lower().endswith(".pdf"):
                images = convert_from_path(file_path, first_page=1, last_page=1, dpi=200)
                img = images[0].convert("RGB")
            else:
                img = Image.open(file_path).convert("RGB")

            words = get_ocr_data(img)
            extracted_text = " ".join(words)
            
            final_results.append({
                "file_name": filename,
                "Easyocr_extracted_dataset": extracted_text
            })

        except Exception as e:
            print(f"❌ Error in {filename}: {e}")

if final_results:
    df = pd.DataFrame(final_results)
    output_csv = "easyocr_extracted_data.csv"
    df.to_csv(output_csv, index=False)
    print(f"\n✅ Successfully processed {len(final_results)} files.")
    print(f"📊 Data saved to: {output_csv}")
else:
    print("\n⚠️ No valid files were processed or folder is empty.")
