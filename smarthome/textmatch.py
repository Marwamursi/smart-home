"""Matching what people type (English / Arabic / Turkish) against the alias lists in knowledge.py.

Whole words are compared, not substrings, so "cheesecake" is not "cake" and "rosemary" is not "rose".
"""
import re
import unicodedata

_ARABIC = str.maketrans({"ة": "ه", "ى": "ي", "ـ": "", "ı": "i"})
# Endings that do not change which thing is meant (after normalisation, so ı=i, ş=s, ğ=g ...).
_ENDINGS = {"s", "es", "ات",
            "lar", "ler", "lari", "leri", "li", "lu", "si", "su", "i", "u", "im", "um", "m"}


def norm(text):
    """Lower case, no accents or Arabic diacritics, one spelling for أ/إ/آ/ا and ة/ه."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c)).translate(_ARABIC)


def words(text):
    return re.findall(r"\w+", norm(text))


def _same_word(typed, alias):
    if typed == alias:
        return True
    for article in ("وال", "بال", "ال"):  # "الدجاج" -> "دجاج"
        if typed.startswith(article) and len(typed) - len(article) >= 2:
            return _same_word(typed[len(article):], alias)
    return len(alias) >= 3 and typed.startswith(alias) and typed[len(alias):] in _ENDINGS


def find(alias, typed_words):
    """Position of the alias (one or more words) inside typed_words, or -1."""
    parts = words(alias)
    for i in range(len(typed_words) - len(parts) + 1):
        if parts and all(_same_word(t, a) for t, a in zip(typed_words[i:], parts)):
            return i
    return -1


def best(text, table, rank=lambda key, alias: 0):
    """Key of the entry whose alias fits best: highest rank, then the longest alias, then the last word."""
    typed, winner = words(text), None
    for key, entry in table.items():
        for alias in [key, *entry["aliases"]]:
            pos = find(alias, typed)
            if pos >= 0:
                score = (rank(key, alias), len(norm(alias)), pos)
                if winner is None or score > winner[0]:
                    winner = (score, key)
    return winner and winner[1]
