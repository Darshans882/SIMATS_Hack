from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import os
from dotenv import load_dotenv

from .database import init_db, get_db
from .models import Seller, Product
from .schemas import SellerCreate, SellerResponse, ProductCreate, ProductResponse, TranscribeResponse
from .voice_service import transcribe_audio, extract_product_info, translate_text, translate_product_data

load_dotenv()

app = FastAPI(title="VoiceBazaar - Rural Marketplace")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LANGUAGES = ["tamil", "hindi", "malayalam", "telugu", "english"]


@app.on_event("startup")
async def startup():
    print("[Startup] Initializing database...")
    init_db()
    print("[Startup] Ready!")


# ===== SELLERS =====
@app.post("/api/sellers", response_model=SellerResponse)
def create_seller(payload: SellerCreate, db: Session = Depends(get_db)):
    """Register or get seller."""
    existing = db.query(Seller).filter(Seller.phone == payload.phone).first()
    if existing:
        return existing

    seller = Seller(**payload.dict())
    db.add(seller)
    db.commit()
    db.refresh(seller)
    return seller


@app.get("/api/sellers/{seller_id}", response_model=SellerResponse)
def get_seller(seller_id: int, db: Session = Depends(get_db)):
    seller = db.query(Seller).filter(Seller.id == seller_id).first()
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    return seller


# ===== VOICE TRANSCRIBE =====
@app.post("/api/voice/transcribe", response_model=TranscribeResponse)
async def transcribe_voice(
    audio: UploadFile = File(...),
    language: str = Query("english"),
    db: Session = Depends(get_db),
):
    """Transcribe audio and extract product info."""
    audio_bytes = await audio.read()

    if len(audio_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty audio")

    try:
        # Transcribe
        stt_result = await transcribe_audio(audio_bytes, language)
        transcript = stt_result["transcript"]
        detected_lang = stt_result["language_detected"]

        # Extract product info
        extracted = await extract_product_info(transcript, detected_lang)

        return TranscribeResponse(
            transcript=transcript,
            language_detected=detected_lang,
            extracted=extracted,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===== PRODUCTS =====
@app.post("/api/products", response_model=ProductResponse)
async def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    """Create a product listing (stored in English only)."""
    
    # If the product info is not in English, translate it to English for storage
    english_name = payload.name
    english_description = payload.description
    
    if payload.seller_language != "english":
        # Translate name to English for storage
        if payload.name:
            english_name = await translate_text(payload.name, payload.seller_language, "english")
        
        # Translate description to English for storage
        if payload.description:
            english_description = await translate_text(payload.description, payload.seller_language, "english")
    
    # Create product with English data
    product_data = payload.dict()
    product_data["name"] = english_name
    product_data["description"] = english_description
    
    product = Product(**product_data)
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product


@app.get("/api/products", response_model=List[ProductResponse])
async def list_products(
    language: str = Query("english"),
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """List products, translated to requested language."""
    products = db.query(Product).filter(Product.is_available == True)\
                .order_by(Product.created_at.desc())\
                .offset(skip).limit(limit).all()
    
    # Translate products to requested language
    translated_products = []
    for product in products:
        product_dict = {
            "id": product.id,
            "seller_id": product.seller_id,
            "seller_name": product.seller_name,
            "seller_phone": product.seller_phone,
            "seller_location": product.seller_location,
            "name": product.name,
            "name_original": product.name_original,
            "quantity": product.quantity,
            "unit": product.unit,
            "price_per_unit": product.price_per_unit,
            "description": product.description,
            "seller_language": product.seller_language,
            "voice_transcript": product.voice_transcript,
            "is_available": product.is_available,
            "created_at": product.created_at,
        }
        
        # Translate to requested language if not English
        if language != "english":
            translated_data = await translate_product_data(product_dict, language)
            product_dict.update(translated_data)
        
        translated_products.append(ProductResponse(**product_dict))
    
    return translated_products


@app.get("/api/products/search", response_model=List[ProductResponse])
async def search_products(
    q: str = Query(...),
    language: str = Query("english"),
    db: Session = Depends(get_db),
):
    """
    Smart multilingual search:
    1. Translate search query to English
    2. Search English database
    3. Translate results back to requested language
    """
    
    # Step 1: Translate search query to English for database search
    english_query = q
    if language != "english":
        try:
            english_query = await translate_text(q, language, "english")
            print(f"[Search] Translated '{q}' ({language}) -> '{english_query}' (english)")
        except Exception as e:
            print(f"[Search] Translation failed, using original query: {str(e)}")
    
    # Step 2: Search the English database
    query = db.query(Product).filter(Product.is_available == True)
    
    # Search in both name and name_original fields
    query = query.filter(
        (Product.name.ilike(f"%{english_query}%")) | 
        (Product.name_original.ilike(f"%{q}%")) |  # Also search original terms
        (Product.name.ilike(f"%{q}%"))  # Direct search in case translation missed something
    )
    
    products = query.order_by(Product.created_at.desc()).limit(20).all()
    
    # Step 3: Translate results back to requested language
    translated_products = []
    for product in products:
        product_dict = {
            "id": product.id,
            "seller_id": product.seller_id,
            "seller_name": product.seller_name,
            "seller_phone": product.seller_phone,
            "seller_location": product.seller_location,
            "name": product.name,
            "name_original": product.name_original,
            "quantity": product.quantity,
            "unit": product.unit,
            "price_per_unit": product.price_per_unit,
            "description": product.description,
            "seller_language": product.seller_language,
            "voice_transcript": product.voice_transcript,
            "is_available": product.is_available,
            "created_at": product.created_at,
        }
        
        # Translate to requested language if not English
        if language != "english":
            translated_data = await translate_product_data(product_dict, language)
            product_dict.update(translated_data)
        
        translated_products.append(ProductResponse(**product_dict))
    
    return translated_products


@app.get("/api/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int, 
    language: str = Query("english"),
    db: Session = Depends(get_db)
):
    """Get a single product, translated to requested language."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product_dict = {
        "id": product.id,
        "seller_id": product.seller_id,
        "seller_name": product.seller_name,
        "seller_phone": product.seller_phone,
        "seller_location": product.seller_location,
        "name": product.name,
        "name_original": product.name_original,
        "quantity": product.quantity,
        "unit": product.unit,
        "price_per_unit": product.price_per_unit,
        "description": product.description,
        "seller_language": product.seller_language,
        "voice_transcript": product.voice_transcript,
        "is_available": product.is_available,
        "created_at": product.created_at,
    }
    
    # Translate to requested language if not English
    if language != "english":
        translated_data = await translate_product_data(product_dict, language)
        product_dict.update(translated_data)
    
    return ProductResponse(**product_dict)


@app.delete("/api/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_available = False
    db.commit()
    return {"message": "Product removed"}


@app.get("/")
def root():
    return {"status": "running", "service": "VoiceBazaar Backend"}
