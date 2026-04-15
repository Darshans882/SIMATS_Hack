from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SellerCreate(BaseModel):
    name: str
    phone: str
    location: Optional[str] = None
    language: str


class SellerResponse(BaseModel):
    id: int
    name: str
    phone: str
    location: Optional[str]
    language: str

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    seller_id: int
    seller_name: str
    seller_phone: str
    seller_location: Optional[str]
    seller_language: str  # Language the seller spoke
    voice_transcript: str
    name: str  # English name
    name_original: Optional[str]  # Original name as spoken
    quantity: Optional[float]
    unit: Optional[str]
    price_per_unit: Optional[float]
    description: Optional[str]  # English description


class ProductResponse(BaseModel):
    id: int
    seller_id: int
    seller_name: str
    seller_phone: str
    seller_location: Optional[str]
    name: str  # Will be translated based on request language
    name_original: Optional[str]
    quantity: Optional[float]
    unit: Optional[str]
    price_per_unit: Optional[float]
    description: Optional[str]  # Will be translated based on request language
    seller_language: str
    voice_transcript: Optional[str]
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TranscribeResponse(BaseModel):
    transcript: str
    language_detected: str
    extracted: dict
