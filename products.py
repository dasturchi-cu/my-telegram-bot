from typing import List, Dict


PRODUCTS: List[Dict[str, str]] = [
    {"name": "Titan", "price": "70 000", "emoji": "💥"},
    {"name": "Britan", "price": "70 000", "emoji": "💥"},
    {"name": "Atirgul", "price": "140 000", "emoji": "💥"},
    {"name": "7 shot (katta)", "price": "160 000", "emoji": "💥"},
    {"name": "Chipah", "price": "140 000", "emoji": "💥"},
    {"name": "Raketa", "price": "60 000", "emoji": "🚀"},
    {"name": "8 tali", "price": "160 000", "emoji": "🎆"},
    {"name": "Mega", "price": "120 000", "emoji": "☄️"},
    {"name": "39 tali", "price": "650 000", "emoji": "✨"},
    {"name": "49 tali", "price": "850 000", "emoji": "🎇"},
    {"name": "Karalevski 8 tali", "price": "175 000", "emoji": "🎆"},
    {"name": "Snovem godom 7 tali", "price": "150 000", "emoji": "🎄"},
    {"name": "Panda 7 tali", "price": "160 000", "emoji": "🐼"},
    {"name": "Salyut 16 tali", "price": "220 000", "emoji": "🧨"},
    {"name": "Panda 16 tali", "price": "280 000", "emoji": "🐼"},
    {"name": "Burgut 16 tali", "price": "280 000", "emoji": "🦅"},
    {"name": "7D 16 tali", "price": "380 000", "emoji": "👑"},
    {"name": "Parashot 16 tali", "price": "180 000", "emoji": "🫥"},
    {"name": "Vostochniy bazar 16 tali", "price": "250 000", "emoji": "🔥"},
    {"name": "9D 19 tali", "price": "400 000", "emoji": "⚡️"},
    {"name": "Happynes 25 tali", "price": "700 000", "emoji": "⚡️"},
    {"name": "Snovem godom 37 tali", "price": "700 000", "emoji": "💥"},
    {"name": "Karalevskiy 37 tali", "price": "550 000", "emoji": "🔥"},
    {"name": "Karnavalniy noch 37 tali", "price": "550 000", "emoji": "🔥"},
    {"name": "Karalevskiy 100 tali", "price": "110$", "emoji": "🔥"},
    {"name": "Karnavalniy noch 110 tali", "price": "110$", "emoji": "🔥"},
    {"name": "Trenya", "price": "70 000", "emoji": "💥"},
]


def format_product_title(p: Dict[str, str]) -> str:
    return f"{p['emoji']} {p['name']} — {p['price']}"


