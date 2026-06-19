import re

class TextProcessor:
    def __init__(self):
        # German filler words
        self.fillers = [
            r"\bähm\b", r"\bäh\b", r"\buhm\b", r"\buh\b",
            r"\bhalso\b", # maybe 'also' depending on context, keeping it simple
            r"\bmmh\b"
        ]
        
    def clean(self, text):
        if not text:
            return ""
            
        cleaned_text = text
        for filler in self.fillers:
            cleaned_text = re.sub(filler, "", cleaned_text, flags=re.IGNORECASE)
            
        # Remove multiple spaces
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        
        # Capitalize first letter if not already
        if cleaned_text and cleaned_text[0].islower():
            cleaned_text = cleaned_text[0].upper() + cleaned_text[1:]
            
        return cleaned_text

    def format(self, text):
        # Simple formatting rules (can be expanded)
        # e.g., "neue zeile" -> \n
        text = re.sub(r'\bneue zeile\b', '\n', text, flags=re.IGNORECASE)
        text = re.sub(r'\bneuer absatz\b', '\n\n', text, flags=re.IGNORECASE)
        return text

    def process_all(self, text):
        if not text:
            return ""
        text = self.clean(text)
        text = self.format(text)
        return text
