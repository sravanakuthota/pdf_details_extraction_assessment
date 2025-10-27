from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime


class ReceiptFile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    file_name: str
    file_path: str
    is_valid: bool = False
    invalid_reason: Optional[str] = None
    is_processed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Receipt(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    purchased_at: Optional[str] = None
    merchant_name: Optional[str] = None
    total_amount: Optional[float] = None
    file_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
