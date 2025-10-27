import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import tempfile
from pathlib import Path
import re


def pdf_to_text(file_path: str) -> str:
    # Convert PDF pages to images and OCR each page
    texts = []
    images = convert_from_path(file_path, dpi=300)
    for img in images:
        texts.append(pytesseract.image_to_string(img))
    return "\n".join(texts)


def extract_fields_from_text(text: str) -> dict:
    # Very naive extraction using regex. This can be improved.
    res = {
        "merchant_name": None,
        "purchased_at": None,
        "total_amount": None,
    }

    # Merchant name: assume first non-empty line
    for line in text.splitlines():
        if line.strip():
            res["merchant_name"] = line.strip()
            break

    # Date: look for common date patterns
    date_match = re.search(r"(\d{4}-\d{2}-\d{2})|(\d{2}/\d{2}/\d{4})|(\d{2}-\d{2}-\d{4})", text)
    if date_match:
        res["purchased_at"] = date_match.group(0)

    # Total amount: look for lines with total or amount
    money_match = re.search(r"total\s*[:]?\s*\$?([0-9]+\.[0-9]{2})", text, re.IGNORECASE)
    if not money_match:
        money_match = re.search(r"\$([0-9]+\.[0-9]{2})", text)
    if money_match:
        res["total_amount"] = float(money_match.group(1))

    return res
