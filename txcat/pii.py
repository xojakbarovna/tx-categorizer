"""Mask card numbers, emails and phone numbers before anything is stored."""

import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")


def luhn_ok(digits: str) -> bool:
    """Luhn checksum: real card numbers pass, random digit strings usually fail."""
    total, double = 0, False
    for ch in reversed(digits):
        n = int(ch)
        if double:
            n *= 2
            if n > 9:
                n -= 9
        total += n
        double = not double
    return total % 10 == 0


def mask_pii(text: str) -> str:
    def card_sub(match: re.Match) -> str:
        digits = re.sub(r"\D", "", match.group())
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            return "[CARD]"
        return match.group()

    text = CARD.sub(card_sub, text)  # cards first, or the phone pattern eats them
    text = EMAIL.sub("[EMAIL]", text)
    return PHONE.sub("[PHONE]", text)
