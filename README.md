# VoiceBazaar — Voice-First Rural Marketplace

A revolutionary voice-driven marketplace designed specifically for rural sellers in India. This platform enables farmers and rural vendors to list products by speaking in their native language (Tamil, Hindi, Malayalam, Telugu, or English), while buyers can search for products in any language with intelligent multilingual translation.

## 🌟 Key Features

### 🎤 Voice-First Product Listing
- **Smart Audio Processing**: Sellers record product details in their native language
- **AI-Powered Extraction**: Automatically extracts product name, quantity, unit, and price from voice recordings
- **Multi-Language Support**: Supports Tamil, Hindi, Malayalam, Telugu, and English
- **No Text Required**: Perfect for users with limited literacy

### 🔍 Intelligent Multilingual Search
- **Universal Language Search**: Search in any supported language and find products listed in any other language
- **Smart Translation Pipeline**: 
  1. Translates search query to English
  2. Searches the unified English database
  3. Translates results back to user's preferred language
- **Semantic Understanding**: Finds relevant products even with different terminology
- **Cross-Language Discovery**: Tamil speakers can find products listed by Hindi speakers and vice versa

### 🗄️ Optimized Data Architecture
- **Single Source of Truth**: All products stored in English in the database
- **No Data Duplication**: Eliminates the need for multiple language versions of the same product
- **Real-Time Translation**: Dynamic translation ensures always up-to-date multilingual access
- **Scalable Design**: Easy to add new languages without database changes

## 🏗️ Technical Architecture

```
Frontend (Port 8080)              Backend (Port 8000)
┌─────────────────────┐          ┌──────────────────────────┐
│ HTML/CSS/JavaScript │    →     │ FastAPI + Python         │
│ Audio Recording     │          │ ┌──────────────────────┐ │
│ Simple UI           │          │ │ Groq Whisper (STT)   │ │
│ Python HTTP Server  │          │ │ LLaMA 3.3 (AI)      │ │
└─────────────────────┘          │ │ Translation Engine   │ │
                                 │ └──────────────────────┘ │
                                 │ PostgreSQL Database      │
                                 └──────────────────────────┘
```

### Core Components

1. **Voice Processing Pipeline**
   - Groq Whisper for Speech-to-Text conversion
   - Language detection and transcription
   - Audio format support: WebM, MP3, WAV

2. **AI-Powered Data Extraction**
   - LLaMA 3.3 for intelligent product information extraction
   - Handles natural language variations and dialects
   - Extracts: product name, quantity, unit, price, description

3. **Translation System**
   - Real-time translation using LLaMA 3.3
   - Bidirectional translation between all supported languages
   - Context-aware translation for product names and descriptions

4. **Database Design**
   - PostgreSQL with optimized schema
   - English-only storage for consistency
   - Seller language tracking for context

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Groq API Key (for AI services)

### 1. Database Setup

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb rural_marketplace

# Connect and verify
sudo -u postgres psql rural_marketplace
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Environment configuration
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Initialize database
python reset_db.py

# Seed with sample data (optional)
python seed.py

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Frontend Setup

```bash
cd frontend

# Start the frontend server
python -m http.server 8080
# Or use the custom server:
python server.py
```

### 4. Access the Application

Open your browser and navigate to: `http://localhost:8080`

## 📱 User Journey

### For Sellers (Product Listing)

1. **Registration**
   - Enter name, phone number, and location
   - Select preferred language

2. **Voice Recording**
   - Click the microphone button
   - Speak product details naturally: *"Naalu kilo tomato irukku, oru kilo pathu rupees"* (Tamil)
   - AI processes and extracts: Product: Tomato, Quantity: 4 kg, Price: ₹10/kg

3. **Confirmation & Listing**
   - Review extracted information
   - Make corrections if needed
   - Confirm to list the product

### For Buyers (Product Search)

1. **Search Interface**
   - Choose preferred language for results
   - Enter search query in any supported language

2. **Intelligent Search**
   - Search: *"healthy salad vegetables"* (English)
   - Or: *"सलाद के लिए सब्जी"* (Hindi)
   - Or: *"சாலட் காய்கறிகள்"* (Tamil)

3. **Results Display**
   - View products in requested language
   - See seller details and contact information
   - Filter by location, price, or availability

## 🔧 API Documentation

### Authentication
Currently, the API is open for development. Authentication will be added in production.

### Core Endpoints

#### Voice Processing
```http
POST /api/voice/transcribe
Content-Type: multipart/form-data

Parameters:
- audio: Audio file (WebM, MP3, WAV)
- language: Source language (optional)

Response:
{
  "transcript": "Naalu kilo tomato irukku",
  "language_detected": "tamil",
  "extracted": {
    "name": "Tomato",
    "quantity": 4,
    "unit": "kg",
    "price_per_unit": 10
  }
}
```

#### Product Management
```http
POST /api/products
Content-Type: application/json

{
  "seller_id": 1,
  "seller_name": "Ravi Kumar",
  "seller_phone": "+91-9876543210",
  "seller_location": "Chennai, Tamil Nadu",
  "seller_language": "tamil",
  "name": "Tomato",
  "quantity": 4,
  "unit": "kg",
  "price_per_unit": 10,
  "voice_transcript": "Naalu kilo tomato irukku"
}
```

#### Multilingual Search
```http
GET /api/products/search?q=tomato&language=hindi

Response:
[
  {
    "id": 1,
    "name": "टमाटर",  // Translated to Hindi
    "quantity": 4,
    "unit": "kg",
    "price_per_unit": 10,
    "seller_name": "Ravi Kumar",
    "seller_phone": "+91-9876543210"
  }
]
```

### Complete API Reference

| Method | Endpoint | Description | Parameters |
|--------|----------|-------------|------------|
| POST | `/api/voice/transcribe` | Process audio and extract product info | `audio`, `language` |
| POST | `/api/products` | Create new product listing | Product data |
| GET | `/api/products` | List all products | `language`, `skip`, `limit` |
| GET | `/api/products/search` | Search products multilingually | `q`, `language` |
| GET | `/api/products/{id}` | Get specific product | `language` |
| DELETE | `/api/products/{id}` | Remove product listing | - |
| POST | `/api/sellers` | Register new seller | Seller data |
| GET | `/api/sellers/{id}` | Get seller information | - |

## 🗃️ Database Schema

### Sellers Table
```sql
CREATE TABLE sellers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    location VARCHAR(300),
    language VARCHAR(20) DEFAULT 'english',
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Products Table
```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    seller_id INTEGER NOT NULL,
    seller_name VARCHAR(200),
    seller_phone VARCHAR(20),
    seller_location VARCHAR(300),
    name VARCHAR(300) NOT NULL,           -- English name
    name_original VARCHAR(300),           -- Original spoken name
    quantity FLOAT,
    unit VARCHAR(50),
    price_per_unit FLOAT,
    description TEXT,                     -- English description
    seller_language VARCHAR(20) DEFAULT 'english',
    voice_transcript TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    is_available BOOLEAN DEFAULT TRUE
);
```

## 🔄 Migration Guide

If you're upgrading from the old multi-language storage system:

```bash
cd backend
python migrate_to_english_only.py
```

This script will:
- Remove duplicate translated products
- Convert existing data to English-only storage
- Update database schema
- Preserve original seller language information

## 🧪 Testing

### Translation Testing
```bash
cd backend
python test_multilingual_search.py
```

### Manual API Testing
```bash
# Test voice transcription
curl -X POST "http://localhost:8000/api/voice/transcribe" \
  -F "audio=@sample.webm" \
  -F "language=tamil"

# Test multilingual search
curl "http://localhost:8000/api/products/search?q=टमाटर&language=hindi"
```

## 🌍 Supported Languages

| Language | Code | Script | Example |
|----------|------|--------|---------|
| Tamil | `tamil` | தமிழ் | தக்காளி (Tomato) |
| Hindi | `hindi` | हिन्दी | टमाटर (Tomato) |
| Malayalam | `malayalam` | മലയാളം | തക്കാളി (Tomato) |
| Telugu | `telugu` | తెలుగు | టమాటో (Tomato) |
| English | `english` | English | Tomato |

## 🚀 Deployment

### Production Environment Variables
```bash
# .env file
DATABASE_URL=postgresql://user:password@localhost/rural_marketplace
GROQ_API_KEY=your_groq_api_key_here
ENVIRONMENT=production
DEBUG=false
```

### Docker Deployment (Optional)
```dockerfile
# Dockerfile example
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-language-support`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Adding New Languages

1. Update `LANGUAGES` list in `backend/app/main.py`
2. Add language mapping in `backend/app/voice_service.py`
3. Test translation functionality
4. Update documentation

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Groq** for providing fast AI inference
- **LLaMA 3.3** for multilingual understanding
- **FastAPI** for the robust backend framework
- **PostgreSQL** for reliable data storage

## 📞 Support

For support, email support@voicebazaar.com or create an issue in this repository.

---

**VoiceBazaar** - Bridging the digital divide through voice-first technology 🎤🌾
