import os
import json
import threading
from django.conf import settings
import google.generativeai as genai

CACHE_FILE = os.path.join(settings.BASE_DIR, 'translation_cache.json')
cache_lock = threading.Lock()

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

def save_cache(cache):
    with cache_lock:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)

def translate(text, target_lang):
    if not target_lang or target_lang.lower() == 'english' or target_lang.lower() == 'en':
        return text
    
    target_lang = target_lang.capitalize()
    cache = load_cache()
    if target_lang in cache and text in cache[target_lang]:
        return cache[target_lang][text]

    # Call Gemini Flash
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return text # fallback
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"Translate this short agriculture app UI text to {target_lang} natively. Output ONLY the translated text. Do not include markdown or notes.\n\n{text}"
        response = model.generate_content(prompt)
        translated = response.text.replace('`','').strip()
        
        # Remove quotes if they were added
        if translated.startswith('"') and translated.endswith('"'):
            translated = translated[1:-1]
            
        # Save to cache
        if target_lang not in cache:
            cache[target_lang] = {}
        cache[target_lang][text] = translated
        save_cache(cache)
        return translated
    except Exception as e:
        print(f"Translation Error for {text}: {e}")
        return text # fallback
