import sys
import easyocr
import os

if len(sys.argv) != 2:
    print("Usage: python test_ocr_fixed.py <image_path>")
    sys.exit(1)

image_path = sys.argv[1]

if not os.path.exists(image_path):
    print(f"❌ Image not found: {image_path}")
    sys.exit(1)

print(f"📸 Testing OCR on: {image_path}")

try:
    reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    results = reader.readtext(image_path)
    
    if not results:
        print("⚠️ No text detected")
    else:
        # Extract text from results (detail=1 format: [[bbox, (text, conf)], ...])
        texts = [result[1] for result in results if isinstance(result, list) and len(result) > 1]
        text = ' '.join(texts)
        print("\\n✅ EXTRACTED TEXT:")
        print("=" * 50)
        print(text)
        print("✅ OCR working!")
        
except Exception as e:
    print(f"❌ Error: {e}")
    print("Fix VC++ / Torch DLLs")
