"""
Simple EasyOCR test script to check text extraction.
Provide path to an image file as command line argument.
"""

import sys
import easyocr
import os

if len(sys.argv) != 2:
    print("Usage: python test_ocr.py <path_to_image>")
    print("Example: python test_ocr.py venture.png")
    sys.exit(1)

image_path = sys.argv[1]

if not os.path.exists(image_path):
    print(f"❌ Image not found: {image_path}")
    sys.exit(1)

print(f"📸 Testing OCR on: {image_path}")

try:
    print("📦 Loading EasyOCR...")
    reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    
    print("🔍 Extracting text...")
    results = reader.readtext(image_path, detail=0)
    
    if not results:
        print("❌ No text detected.")
    else:
        text = ' '.join(results)
        print("\n✅ EXTRACTED TEXT:")
        print("=" * 50)
        print(text)
        print("=" * 50)
        print("✅ Test complete - OCR is working!")
        
except Exception as e:
    print(f"❌ Error: {e}")
