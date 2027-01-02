import re
from collections import Counter

KEYBOARD_ROWS = (
    "qwerty",
    "qwert",
    "asdf",
    "sdfg",
    "dfgh",
    "fghj",
    "ghjk",
    "hjkl",
    "zxcv",
    "xcvb",
    "cvbn",
    "vbnm",
    "mnbv",
    "nbvc",
    "bvcx",
    "vcxz",
    "poiuy",
    "oiuy",
    "lkjh",
)
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
VOWELS = set("aeiouyAEIOUY")


def _is_suspicious_word(word: str) -> bool:
    lower = word.lower()
    if any(row in lower for row in KEYBOARD_ROWS):
        return True
    if word.isupper() and len(word) <= 6:
        return False
    if len(lower) >= 5 and not any(ch in VOWELS for ch in lower):
        return True
    if re.search(r"[^aeiouyAEIOUY']{7,}", word):
        return True
    if re.search(r"(.)\1{3,}", lower):
        return True
    return False


def validate_claim_input(text: object, vectorizer=None) -> dict:
    """Validate claim input before calling ML or external verification APIs."""
    if not isinstance(text, str):
        return {
            "status": "empty",
            "label": "Missing input",
            "reason": "Enter a headline or article before running analysis.",
        }

    cleaned = text.strip()
    if not cleaned:
        return {
            "status": "empty",
            "label": "Missing input",
            "reason": "Enter a headline or article before running analysis.",
        }

    non_space = re.sub(r"\s+", "", cleaned)
    alpha_ascii = re.findall(r"[A-Za-z]", cleaned)

    if any(ord(ch) > 127 for ch in non_space):
        if len(alpha_ascii) / len(non_space) < 0.3:
            return {
                "status": "unsupported_language",
                "label": "Unsupported language",
                "reason": "Only English claims are supported right now.",
            }

    if len(alpha_ascii) / len(non_space) < 0.45:
        return {
            "status": "invalid_gibberish",
            "label": "Invalid / Gibberish",
            "reason": "Too many symbols or numbers to be a valid news claim.",
        }

    words = WORD_RE.findall(cleaned)
    if len(cleaned) < 20 or len(words) < 4:
        return {
            "status": "too_short",
            "label": "Too short",
            "reason": "Please enter a complete headline or claim (at least 20 characters and 4 English words).",
        }

    lower_words = [w.lower() for w in words]
    top_count = Counter(lower_words).most_common(1)[0][1]
    if len(set(lower_words)) < 3 or (
        len(lower_words) >= 5 and top_count / len(lower_words) > 0.6
    ):
        return {
            "status": "invalid_gibberish",
            "label": "Invalid / Gibberish",
            "reason": "Input is too repetitive to be a valid news claim.",
        }

    suspicious = [w for w in words if _is_suspicious_word(w)]
    if len(suspicious) / len(words) >= 0.4:
        return {
            "status": "invalid_gibberish",
            "label": "Invalid / Gibberish",
            "reason": "Text appears to contain random characters or keyboard mashing.",
        }

    if vectorizer is not None:
        vocab = getattr(vectorizer, "vocabulary_", None)
        if vocab:
            stop_words = set()
            get_sw = getattr(vectorizer, "get_stop_words", None)
            if callable(get_sw):
                sw = get_sw()
                if sw:
                    stop_words = set(sw)
            content_words = [w for w in lower_words if w not in stop_words and len(w) >= 2]
            if len(content_words) >= 3:
                known = [w for w in content_words if w in vocab]
                if len(known) == 0 or (
                    len(content_words) >= 4
                    and len(known) < 2
                    and (len(known) / len(content_words)) < 0.25
                ):
                    return {
                        "status": "invalid_gibberish",
                        "label": "Invalid / Gibberish",
                        "reason": "Too few recognizable English words to verify as a claim.",
                    }

    return {"status": "valid", "label": "Valid", "reason": "", "cleaned": cleaned}
