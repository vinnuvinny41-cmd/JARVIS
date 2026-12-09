"""Shared lightweight language detection for chat and speech."""
import re

HINGLISH_WORDS = {
    "mujhe", "tum", "tumhe", "tumhara", "tumhari", "tumhare",
    "kya", "kyu", "kyun", "kyon", "kaise", "kese", "batao", "bata",
    "hai", "hain", "ho", "hota", "hoti", "hote", "kar", "kr",
    "karo", "krna", "karna", "krke", "karke", "mera", "meri",
    "mere", "apna", "apni", "apne", "aap", "acha", "accha", "abhi",
    "aaj", "kal", "wala", "wali", "wale", "chahiye", "nahi", "nahin",
    "nhi", "ni", "kaha", "kahan", "kaun", "kon", "kitna", "kitne",
    "kitni", "mein", "par", "pe", "kyunki", "kyuki", "liye",
    "lagta", "sakta", "sakti", "sakte", "raha", "rha", "rahi", "rhi",
    "rahe", "rhe", "krega", "karega", "kregi", "karegi", "krta",
    "karta", "krti", "karti", "baj", "baje"
}


# These tokens also occur in ordinary English (e.g. "per se", "on par",
# "PE ratio", "Ho Chi Minh"). Require another Hindi cue for them.
AMBIGUOUS_WORDS = {"par", "pe", "ho", "ni", "kon", "kar", "kr", "hai", "baj"}


# Distinctive Roman Telugu cues; avoid common English words such as "name".
ROMAN_TELUGU_WORDS = {
    "nuvvu", "nenu", "naaku", "naku", "cheppu", "cheppandi",
    "unnavu", "unnaru", "unnanu", "emiti", "enduku", "ekkada",
    "eppudu", "chestunnavu", "chestunnaru", "kavali", "vaddu",
    "teliyadu", "bagunnanu", "bagunnava", "meeru", "cheyyi",
}


def detect_language(message):
    text = message.strip()

    if not text:
        return "English"

    if any("\u0C00" <= ch <= "\u0C7F" for ch in text):
        return "Telugu"

    if any("\u0900" <= ch <= "\u097F" for ch in text):
        return "Hindi"

    words = re.findall(r"[a-zA-Z]+", text.lower())

    if set(words) & ROMAN_TELUGU_WORDS:
        return "Telugu"

    if any(word in HINGLISH_WORDS - AMBIGUOUS_WORDS for word in words) or (len(set(words) & AMBIGUOUS_WORDS) >= 2):
        return "Hinglish"

    return "English"


def speech_language(text):
    return {"Hindi": "hi", "Hinglish": "hi", "Telugu": "te", "English": "en"}[detect_language(text)]
