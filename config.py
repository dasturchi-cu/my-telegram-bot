"""
Bot konfiguratsiya fayli
Token va boshqa sozlamalar bu yerda saqlanadi
"""

# Bot token (Bu tokenni o'zingizning tokeningiz bilan almashtiring)
BOT_TOKEN = "8434920453:AAH-ST6xDleAXSVfLTUleAAQlF0Ag2uXb0E"

# Bot sozlamalari
BOT_SETTINGS = {
    "parse_mode": "HTML",  # HTML yoki Markdown
    "skip_pending": True,  # Kutib turgan xabarlarni o'tkazib yuborish
}

# Boshqa sozlamalar
ADMIN_IDS = []  # Admin foydalanuvchilar IDlari (masalan: [123456789, 987654321])

# Aiogram uchun sozlamalar
CHANNEL_USERNAME = "@paqildoqlar_salyutlar_savdosi"  # Obuna tekshiriladigan kanal
ADMIN_USERNAME = "@Paqildoq_adm1n"            # Admin username

# Buyurtmalar yuboriladigan guruh/chat ID (musbat ID guruh uchun, manfiy superguruh uchun)
# Masalan: -1001234567890 — superguruh ID. Bilmasangiz vaqtincha 0 qoldiring va keyin to'ldiring.
ORDERS_CHAT_ID = -1003076416123

