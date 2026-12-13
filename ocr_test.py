"""Manual end-to-end OCR smoke test.

Run with: python ocr_test.py
Place a sample package image at ./test.jpg first.
"""
import json
from pathlib import Path

from ocr_engine import run_ocr
from extractor import extract_product_label


def main():
    image_path = Path("test.jpg")
    if not image_path.exists():
        raise SystemExit("Could not find test.jpg. Add a sample image and run again.")

    ocr_results = run_ocr(str(image_path))
    extracted = extract_product_label(ocr_results)

    print("\n========== OCR TEXT ==========\n")
    for item in ocr_results:
        print(f"{item['text']}  | confidence: {item['confidence']:.2f}")

    print("\n========== STRUCTURED DATA ==========\n")
    print(json.dumps(extracted, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
