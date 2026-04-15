import json
import re
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

LANGUAGE_MAP = {
    "tamil": "ta",
    "hindi": "hi",
    "malayalam": "ml",
    "telugu": "te",
    "english": "en",
}

REVERSE_LANGUAGE_MAP = {v: k for k, v in LANGUAGE_MAP.items()}

LANGUAGE_NAMES = {
    "tamil": "Tamil",
    "hindi": "Hindi",
    "malayalam": "Malayalam",
    "telugu": "Telugu",
    "english": "English",
}


async def transcribe_audio(audio_bytes: bytes, language: str = None) -> dict:
    """Transcribe audio using Groq Whisper."""
    try:
        # Map language name to code if provided
        lang_code = LANGUAGE_MAP.get(language) if language else None
        
        transcription = client.audio.transcriptions.create(
            file=("audio.webm", audio_bytes, "audio/webm"),
            model="whisper-large-v3",
            language=lang_code,
        )

        detected_lang = REVERSE_LANGUAGE_MAP.get(getattr(transcription, "language", "en"), "english")

        return {
            "transcript": transcription.text,
            "language_detected": detected_lang,
        }
    except Exception as e:
        print(f"[Voice] Transcription error: {str(e)}")
        raise


async def extract_product_info(transcript: str, language: str) -> dict:
    """Extract product details from transcript using LLaMA."""
    try:
        prompt = f"""You are a product listing assistant for a rural Indian marketplace.
The seller spoke in {language} and said: "{transcript}"

TASK: Extract product details and return ONLY valid JSON (no markdown, no explanation, no extra text).

EXAMPLES:
- Input: "5 kg tomato 100 rupees" → {{"name": "Tomato", "name_original": "tomato", "quantity": 5, "unit": "kg", "price_per_unit": 100, "description": null}}
- Input: "naalu kilo apple pathu rupees" → {{"name": "Apple", "name_original": "apple", "quantity": 4, "unit": "kg", "price_per_unit": 10, "description": null}}
- Input: "2 dozen eggs 60 rupees" → {{"name": "Eggs", "name_original": "eggs", "quantity": 2, "unit": "dozen", "price_per_unit": 60, "description": null}}
- Input: "10 litre milk 50 rupees" → {{"name": "Milk", "name_original": "milk", "quantity": 10, "unit": "litre", "price_per_unit": 50, "description": null}}

RULES:
1. Extract the PRODUCT NAME in English (capitalize first letter)
2. Extract the QUANTITY as a number (must be a number, not null if mentioned)
3. Extract the UNIT (kg, litre, piece, dozen, bundle, etc.)
4. Extract the PRICE PER UNIT as a number in INR (must be a number, not null if mentioned)
5. Keep name_original as the original product name spoken
6. If any field is not mentioned, use null

REQUIRED JSON FORMAT (no extra fields):
{{
  "name": "English product name",
  "name_original": "original name as spoken",
  "quantity": <number or null>,
  "unit": "kg/litre/piece/dozen/bundle/etc or null",
  "price_per_unit": <number or null>,
  "description": "extra details or null"
}}

Return ONLY the JSON object. No markdown. No explanation."""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a JSON extractor. Return ONLY valid JSON with no markdown, no explanation, no extra text."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=256,
        )

        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        extracted = json.loads(raw)
        return extracted
    except Exception as e:
        print(f"[Voice] Extraction error: {str(e)}")
        return {
            "name": transcript[:50],
            "name_original": transcript[:50],
            "quantity": None,
            "unit": None,
            "price_per_unit": None,
            "description": None,
        }


async def translate_text(text: str, from_language: str, to_language: str) -> str:
    """Translate any text using LLaMA."""
    if from_language == to_language:
        return text
    
    try:
        from_lang_name = LANGUAGE_NAMES.get(from_language, from_language)
        to_lang_name = LANGUAGE_NAMES.get(to_language, to_language)
        
        prompt = f"""Translate "{text}" from {from_lang_name} to {to_lang_name}.
Return ONLY the translated text, nothing else."""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a translator. Return only the translated text, no explanation."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=100,
        )

        translated = response.choices[0].message.content.strip()
        return translated
    except Exception as e:
        print(f"[Voice] Translation error: {str(e)}")
        return text


async def translate_product_name(product_name: str, from_language: str, to_language: str) -> str:
    """Translate product name using LLaMA."""
    return await translate_text(product_name, from_language, to_language)


async def translate_product_data(product_data: dict, to_language: str) -> dict:
    """Translate product data to target language."""
    if to_language == "english":
        return product_data
    
    try:
        # Translate the product name and description
        translated_data = product_data.copy()
        
        if product_data.get("name"):
            translated_data["name"] = await translate_text(
                product_data["name"], "english", to_language
            )
        
        if product_data.get("description"):
            translated_data["description"] = await translate_text(
                product_data["description"], "english", to_language
            )
            
        return translated_data
    except Exception as e:
        print(f"[Voice] Product translation error: {str(e)}")
        return product_data
