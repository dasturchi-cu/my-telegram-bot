from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from typing import List
from products import PRODUCTS, format_product_title


def contact_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(KeyboardButton("📱 Raqamni yuborish", request_contact=True))
    return kb


def regions_keyboard() -> ReplyKeyboardMarkup:
    regions: List[str] = [
        "Toshkent", "Sirdaryo", "Jizzax", "Samarqand", "Qashqadaryo",
        "Surxondaryo", "Farg'ona", "Namangan", "Andijon", "Navoiy",
        "Buxoro", "Xorazm", "Qoraqalpog'iston"
    ]
    kb = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for r in regions:
        kb.add(KeyboardButton(r))
    return kb


def products_keyboard() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardMarkup(row_width=1)
    for idx, p in enumerate(PRODUCTS):
        ikb.add(InlineKeyboardButton(format_product_title(p), callback_data=f"prod:{idx}"))
    return ikb


def quantity_keyboard() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardMarkup(row_width=3)
    for n in [1, 2, 3, 5, 10]:
        ikb.insert(InlineKeyboardButton(str(n), callback_data=f"qty:{n}"))
    ikb.add(InlineKeyboardButton("Bekor qilish", callback_data="cancel"))
    return ikb


