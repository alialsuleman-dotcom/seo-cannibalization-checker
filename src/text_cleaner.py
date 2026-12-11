import re

def normalize_arabic(text: str) -> str:
    text = re.sub(r'[\u0622\u0623\u0625]', '\u0627', text)
    return text.replace('\u0629', '\u0647')

def clean_text(raw: str) -> str:
    return normalize_arabic(str(raw).lower()).strip()
