"""Baseline categorizer: keyword rules."""

RULES = {
    "food": ["KORZINKA", "MAKRO", "OSH CENTER", "EVOS", "PIZZA"],
    "transport": ["YANDEX", "TAXI", "RAILWAYS", "PETROL"],
    "utilities": ["UZMOBILE", "BEELINE", "GAZ", "ELEKTR"],
    "shopping": ["MEDIAPARK", "TEXNOMART", "ZARA", "OLX"],
    "salary": ["SALARY", "PAYROLL", "STIPEND"],
    "entertainment": ["NETFLIX", "SPOTIFY", "CINEMAX", "STEAM"],
}


def categorize(description: str) -> str:
    """First category whose keyword appears in the description wins."""
    for category, keywords in RULES.items():
        if any(keyword in description for keyword in keywords):
            return category
    return "other"
