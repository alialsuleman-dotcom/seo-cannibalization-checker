import html
import re

ARABIC_DIACRITICS = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670]")
HTML_TAG_RE = re.compile(r"<[^>]+>")
NON_WORD_RE = re.compile(r"[^\w\s\u0600-\u06FF]+")


def normalize_arabic(text: str) -> str:
    # Unify alef variants and teh marbuta so Arabic SEO titles match reliably
    # even when writers are inconsistent with hamza placement.
    text = ARABIC_DIACRITICS.sub("", text)
    text = text.replace("\u0640", "")
    text = re.sub(r"[\u0622\u0623\u0625]", "\u0627", text)
    text = text.replace("\u0649", "\u064A")
    text = text.replace("\u0629", "\u0647")
    return text


def clean_text(raw: str) -> str:
    if not isinstance(raw, str):
        return ""
    text = html.unescape(raw)
    text = HTML_TAG_RE.sub(" ", text)
    text = normalize_arabic(text.lower())
    text = NON_WORD_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()
