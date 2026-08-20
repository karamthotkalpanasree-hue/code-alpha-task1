"""
Language Translation Engine Module
Handles translation using multiple API services (Google Translate, MyMemory, LibreTranslate)
with intelligent fallbacks, caching, and Text-to-Speech support.
"""

import os
import json
import urllib.request
import urllib.parse
import threading

# Supported Languages mapping (Language Name -> Code)
LANGUAGES = {
    "Auto Detect": "auto",
    "Afrikaans": "af",
    "Albanian": "sq",
    "Arabic": "ar",
    "Bengali": "bn",
    "Bulgarian": "bg",
    "Catalan": "ca",
    "Chinese (Simplified)": "zh-CN",
    "Chinese (Traditional)": "zh-TW",
    "Croatian": "hr",
    "Czech": "cs",
    "Danish": "da",
    "Dutch": "nl",
    "English": "en",
    "Estonian": "et",
    "Finnish": "fi",
    "French": "fr",
    "German": "de",
    "Greek": "el",
    "Gujarati": "gu",
    "Hebrew": "he",
    "Hindi": "hi",
    "Hungarian": "hu",
    "Indonesian": "id",
    "Italian": "it",
    "Japanese": "ja",
    "Kannada": "kn",
    "Korean": "ko",
    "Latvian": "lv",
    "Lithuanian": "lt",
    "Malay": "ms",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Nepali": "ne",
    "Norwegian": "no",
    "Persian": "fa",
    "Polish": "pl",
    "Portuguese": "pt",
    "Punjabi": "pa",
    "Romanian": "ro",
    "Russian": "ru",
    "Serbian": "sr",
    "Spanish": "es",
    "Swahili": "sw",
    "Swedish": "sv",
    "Tamil": "ta",
    "Telugu": "te",
    "Thai": "th",
    "Turkish": "tr",
    "Ukrainian": "uk",
    "Urdu": "ur",
    "Vietnamese": "vi"
}

# Code to Name mapping
CODE_TO_LANG = {code: name for name, code in LANGUAGES.items()}

# Offline Fallback Dictionary for standard phrases when offline
OFFLINE_DICTIONARY = {
    ("en", "es"): {
        "hello": "Hola", "thank you": "Gracias", "welcome": "Bienvenido",
        "good morning": "Buenos días", "goodbye": "Adiós", "yes": "Sí", "no": "No",
        "how are you": "Cómo estás", "my name is": "Mi nombre es"
    },
    ("en", "fr"): {
        "hello": "Bonjour", "thank you": "Merci", "welcome": "Bienvenue",
        "good morning": "Bonjour", "goodbye": "Au revoir", "yes": "Oui", "no": "Non",
        "how are you": "Comment allez-vous", "my name is": "Je m'appelle"
    },
    ("en", "de"): {
        "hello": "Hallo", "thank you": "Danke", "welcome": "Willkommen",
        "good morning": "Guten Morgen", "goodbye": "Auf Wiedersehen", "yes": "Ja", "no": "Nein",
        "how are you": "Wie geht es Ihnen", "my name is": "Mein Name ist"
    },
    ("en", "hi"): {
        "hello": "नमस्ते (Namaste)", "thank you": "धन्यवाद (Dhanyavaad)", "welcome": "स्वागत है",
        "good morning": "सुप्रभात", "goodbye": "अलविदा", "yes": "हाँ", "no": "नहीं",
        "how are you": "आप कैसे हैं?", "my name is": "मेरा नाम है"
    },
    ("en", "te"): {
        "hello": "నమస్కారం (Namaskaram)", "thank you": "ధన్యవాదాలు (Dhanyavadalu)",
        "good morning": "శుభోదయం", "goodbye": "సెలవు", "yes": "అవును", "no": "కాదు"
    },
    ("en", "ta"): {
        "hello": "வணக்கம் (Vanakkam)", "thank you": "நன்றி (Nandri)",
        "good morning": "காலை வணக்கம்", "goodbye": "சென்று வருகிறேன்", "yes": "ஆம்", "no": "இல்லை"
    },
    ("en", "ja"): {
        "hello": "こんにちは (Konnichiwa)", "thank you": "ありがとう (Arigatou)",
        "good morning": "おはようございます", "goodbye": "さようなら", "yes": "はい", "no": "いいえ"
    }
}


def translate_with_deep_translator(text: str, source_lang: str, target_lang: str) -> str:
    """Try translating using deep_translator package."""
    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source=source_lang, target=target_lang)
        result = translator.translate(text)
        if result:
            return result
    except Exception:
        pass
    return None


def translate_with_mymemory(text: str, source_lang: str, target_lang: str) -> str:
    """Translate using MyMemory API standard endpoint."""
    try:
        src = "autodetect" if source_lang == "auto" else source_lang
        langpair = f"{src}|{target_lang}"
        encoded_text = urllib.parse.quote(text)
        url = f"https://api.mymemory.translated.net/get?q={encoded_text}&langpair={langpair}"
        
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data and "responseData" in data and "translatedText" in data["responseData"]:
                translated = data["responseData"]["translatedText"]
                if translated and not translated.startswith("MYMEMORY WARNING"):
                    return translated
    except Exception:
        pass
    return None


def translate_with_google_web(text: str, source_lang: str, target_lang: str) -> str:
    """Translate using Google Translate direct single_rpc web endpoint."""
    try:
        sl = "auto" if source_lang == "auto" else source_lang
        encoded_text = urllib.parse.quote(text)
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={sl}&tl={target_lang}&dt=t&q={encoded_text}"
        
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data and isinstance(data, list) and len(data) > 0 and data[0]:
                translated_parts = [item[0] for item in data[0] if item and item[0]]
                if translated_parts:
                    return "".join(translated_parts)
    except Exception:
        pass
    return None


def translate_offline_fallback(text: str, source_lang: str, target_lang: str) -> str:
    """Fallback offline dictionary search."""
    clean_text = text.strip().lower()
    pair = (source_lang if source_lang != "auto" else "en", target_lang)
    
    if pair in OFFLINE_DICTIONARY and clean_text in OFFLINE_DICTIONARY[pair]:
        return OFFLINE_DICTIONARY[pair][clean_text]
        
    return f"[Offline Mode] Translated ({target_lang}): {text}"


def translate_text(text: str, source_lang_name: str, target_lang_name: str) -> dict:
    """
    Main translation entry point.
    Tries multiple engines in sequence: deep_translator -> Google Web -> MyMemory -> Offline Fallback.
    Returns dict with keys: 'translated_text', 'source_lang', 'target_lang', 'engine_used'.
    """
    text = text.strip()
    if not text:
        return {"translated_text": "", "source_lang": source_lang_name, "target_lang": target_lang_name, "engine": "None"}

    source_code = LANGUAGES.get(source_lang_name, "auto")
    target_code = LANGUAGES.get(target_lang_name, "en")

    # 1. Try deep_translator
    res = translate_with_deep_translator(text, source_code, target_code)
    if res:
        return {"translated_text": res, "source_lang": source_lang_name, "target_lang": target_lang_name, "engine": "Google Translate (deep-translator)"}

    # 2. Try Google Web API
    res = translate_with_google_web(text, source_code, target_code)
    if res:
        return {"translated_text": res, "source_lang": source_lang_name, "target_lang": target_lang_name, "engine": "Google Translate API"}

    # 3. Try MyMemory API
    res = translate_with_mymemory(text, source_code, target_code)
    if res:
        return {"translated_text": res, "source_lang": source_lang_name, "target_lang": target_lang_name, "engine": "MyMemory API"}

    # 4. Fallback Offline Mode
    res = translate_offline_fallback(text, source_code, target_code)
    return {"translated_text": res, "source_lang": source_lang_name, "target_lang": target_lang_name, "engine": "Offline Fallback"}


def speak_text(text: str, lang_name: str = "English"):
    """
    Text-to-Speech engine using gTTS or pyttsx3 or system speech command.
    Runs asynchronously in a background thread to prevent UI freezing.
    """
    def _speak_worker():
        if not text.strip():
            return

        lang_code = LANGUAGES.get(lang_name, "en")
        if lang_code == "auto":
            lang_code = "en"

        # Try gTTS (Google Text-to-Speech)
        try:
            from gtts import gTTS
            import tempfile
            import os
            
            tts = gTTS(text=text, lang=lang_code, slow=False)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                temp_filename = fp.name
            tts.save(temp_filename)

            # Play audio using available media player
            if os.system(f"ffplay -nodisp -autoexit {temp_filename} >/dev/null 2>&1") != 0:
                if os.system(f"mpg123 -q {temp_filename} >/dev/null 2>&1") != 0:
                    os.system(f"aplay {temp_filename} >/dev/null 2>&1")
            
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            return
        except Exception:
            pass

        # Try pyttsx3 (Offline TTS)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
            return
        except Exception:
            pass

        # Try linux native espeak or spd-say
        try:
            os.system(f"spd-say \"{text}\" >/dev/null 2>&1 || espeak \"{text}\" >/dev/null 2>&1")
        except Exception:
            pass

    threading.Thread(target=_speak_worker, daemon=True).start()
