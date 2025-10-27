from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select, Session
from pathlib import Path
import shutil
import os
from datetime import datetime

from .db import create_db_and_tables, get_session
from .models import ReceiptFile, Receipt
from .ocr_utils import pdf_to_text, extract_fields_from_text

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post("/upload")
def upload_receipt(file: UploadFile = File(...), session: Session = Depends(get_session)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    # Check for duplicate
    db_file = session.exec(select(ReceiptFile).where(ReceiptFile.file_name == file.filename)).first()
    now = datetime.utcnow()
    if db_file:
        db_file.file_path = str(file_path)
        db_file.updated_at = now
    else:
        db_file = ReceiptFile(file_name=file.filename, file_path=str(file_path), created_at=now, updated_at=now)
        session.add(db_file)
    session.commit()
    return {"message": "File uploaded", "file_id": db_file.id}

@app.post("/validate")
def validate_receipt(file_id: int = Form(...), session: Session = Depends(get_session)):
    db_file = session.get(ReceiptFile, file_id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found.")
    try:
        # Try to open as PDF
        from pypdf import PdfReader
        PdfReader(db_file.file_path)
        db_file.is_valid = True
        db_file.invalid_reason = None
    except Exception as e:
        db_file.is_valid = False
        db_file.invalid_reason = str(e)
    db_file.updated_at = datetime.utcnow()
    session.add(db_file)
    session.commit()
    return {"file_id": db_file.id, "is_valid": db_file.is_valid, "invalid_reason": db_file.invalid_reason}

@app.post("/process")
def process_receipt(file_id: int = Form(...), session: Session = Depends(get_session)):
    db_file = session.get(ReceiptFile, file_id)
    if not db_file or not db_file.is_valid:
        raise HTTPException(status_code=400, detail="File not found or not valid.")
    text = pdf_to_text(db_file.file_path)
    fields = extract_fields_from_text(text)
    now = datetime.utcnow()
    receipt = session.exec(select(Receipt).where(Receipt.file_path == db_file.file_path)).first()
    if receipt:
        # Update
        receipt.merchant_name = fields["merchant_name"]
        receipt.purchased_at = fields["purchased_at"]
        receipt.total_amount = fields["total_amount"]
        receipt.updated_at = now
    else:
        receipt = Receipt(
            merchant_name=fields["merchant_name"],
            purchased_at=fields["purchased_at"],
            total_amount=fields["total_amount"],
            file_path=db_file.file_path,
            created_at=now,
            updated_at=now,
        )
        session.add(receipt)
    db_file.is_processed = True
    db_file.updated_at = now
    session.add(db_file)
    session.commit()
    return {"receipt_id": receipt.id, **fields}

@app.get("/receipts")
def list_receipts(session: Session = Depends(get_session)):
    receipts = session.exec(select(Receipt)).all()
    return receipts

@app.get("/receipts/{receipt_id}")
def get_receipt(receipt_id: int, session: Session = Depends(get_session)):
    receipt = session.get(Receipt, receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found.")
    return receipt
