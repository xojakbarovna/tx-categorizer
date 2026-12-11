"""Generate a synthetic, deliberately messy bank statement with labels."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

MERCHANTS = {
    "food": ["KORZINKA", "MAKRO", "OSH CENTER", "EVOS", "BELLISSIMO PIZZA"],
    "transport": ["YANDEX GO", "MY TAXI", "UZ RAILWAYS", "PETROL STATION"],
    "utilities": ["UZMOBILE", "BEELINE", "HUDUDGAZTA'MINOT", "ELEKTR ENERGIYA"],
    "shopping": ["MEDIAPARK", "TEXNOMART", "ZARA", "OLX"],
    "salary": ["SALARY", "PAYROLL", "STIPENDIYA"],
    "entertainment": ["NETFLIX", "SPOTIFY", "CINEMAX", "STEAM"],
}

# Amount ranges in UZS (min, max)
RANGES = {
    "food": (15_000, 250_000),
    "transport": (8_000, 120_000),
    "utilities": (30_000, 400_000),
    "shopping": (50_000, 3_000_000),
    "salary": (2_000_000, 9_000_000),
    "entertainment": (20_000, 200_000),
}

CITIES = ["TASHKENT", "SAMARKAND", "BUKHARA", ""]


def add_typo(name: str) -> str:
    """20% of the time, drop one letter from the merchant name."""
    if len(name) < 5 or random.random() > 0.2:
        return name
    i = random.randrange(1, len(name) - 1)
    return name[:i] + name[i + 1 :]


def make_description(name: str) -> str:
    city = random.choice(CITIES)
    parts = [add_typo(name), f"{random.randint(1, 99):04d}", city]
    text = " ".join(p for p in parts if p)
    roll = random.random()
    if roll < 0.10:
        text += " +998" + "".join(random.choice("0123456789") for _ in range(9))
    elif roll < 0.15:
        text += " CARD 4111111111111111"  # a well-known test card number
    return text.lower() if random.random() < 0.3 else text


def format_amount(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def generate(n: int = 400, seed: int = 42, path: str = "data/transactions.csv"):
    random.seed(seed)
    start = date(2026, 1, 1)
    Path(path).parent.mkdir(exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "description", "amount", "category"])
        for _ in range(n):
            category = random.choice(list(MERCHANTS))
            amount = random.randint(*RANGES[category])
            if category != "salary":
                amount = -amount
            day = start + timedelta(days=random.randint(0, 330))
            fmt = random.choice(["%d.%m.%Y", "%Y-%m-%d"])
            description = make_description(random.choice(MERCHANTS[category]))
            writer.writerow(
                [day.strftime(fmt), description, format_amount(amount), category]
            )
    print(f"Wrote {n} rows to {path}")


if __name__ == "__main__":
    generate()
