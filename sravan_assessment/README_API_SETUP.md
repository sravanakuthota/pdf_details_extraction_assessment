# Automate Accounts Developer Hiring Assessment - API & Setup Guide

## Setup Instructions

1. **Install Python 3.8+**
2. **Install system dependencies:**
   - [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (add to PATH)
   - [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/) (add `bin` to PATH)
3. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Run the API server:**
   ```powershell
   uvicorn app.main:app --reload
   ```

## API Usage

### 1. Upload a Receipt
- **POST** `/upload`
- Form-data: `file` (PDF)
- Returns: `{ "message": ..., "file_id": ... }`

### 2. Validate a Receipt
- **POST** `/validate`
- Form-data: `file_id` (int)
- Returns: `{ "file_id": ..., "is_valid": ..., "invalid_reason": ... }`

### 3. Process a Receipt (OCR)
- **POST** `/process`
- Form-data: `file_id` (int)
- Returns: `{ "receipt_id": ..., "merchant_name": ..., "purchased_at": ..., "total_amount": ... }`

### 4. List Receipts
- **GET** `/receipts`
- Returns: List of receipts

### 5. Get Receipt by ID
- **GET** `/receipts/{id}`
- Returns: Receipt details

## Notes
- Uploaded files are stored in the `uploads/` directory.
- The SQLite database is `receipts.db` in the project root.
- Duplicate uploads update the existing record.
- For best OCR results, ensure Tesseract and Poppler are installed and in your PATH.
