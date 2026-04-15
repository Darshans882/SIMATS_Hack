from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from .database import Base


class Seller(Base):
    __tablename__ = "sellers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    location = Column(String(300))
    language = Column(String(20), default="tamil")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, nullable=False)
    seller_name = Column(String(200))
    seller_phone = Column(String(20))
    seller_location = Column(String(300))

    # Store everything in English for consistency
    name = Column(String(300), nullable=False)  # English name
    name_original = Column(String(300))  # Original name as spoken by seller
    quantity = Column(Float)
    unit = Column(String(50))
    price_per_unit = Column(Float)
    description = Column(Text)  # English description
    
    # Track the language the seller originally spoke
    seller_language = Column(String(20), default="english")

    voice_transcript = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_available = Column(Boolean, default=True)
