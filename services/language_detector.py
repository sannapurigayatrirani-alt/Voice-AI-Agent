from langdetect import detect

class LanguageDetector:
    def detect(self, text: str) -> str:
        try:
            code = detect(text.lower())
            mapping = {"en": "English", "hi": "Hindi", "ta": "Tamil"}
            return mapping.get(code, "English")
        except:
            return "English"
