# Telegram Bot

Bu Telegram bot uchun asosiy struktura.

## 📋 Talablar

Python 3.7+ kerak.

## 🚀 O'rnatish

1. Kerakli paketlarni o'rnatish:
```bash
pip install -r requirements.txt
```

2. `config.py` faylida bot tokeningizni o'rnating:
```python
BOT_TOKEN = "SIZNING_TOKENINGIZ"
```

## ▶️ Ishga tushirish

```bash
python bot.py
```

## 📁 Struktura

```
.
├── bot.py              # Asosiy bot fayli
├── config.py           # Konfiguratsiya sozlamalari
├── requirements.txt    # Python paketlari
└── README.md          # Bu fayl
```

## 🔧 Sozlamalar

Barcha sozlamalar `config.py` faylida joylashgan:
- `BOT_TOKEN` - Bot token
- `BOT_SETTINGS` - Bot sozlamalari
- `ADMIN_IDS` - Admin foydalanuvchilar IDlari

## 📝 Buyruqlar

- `/start` - Botni ishga tushirish
- `/help` - Yordam olish
- `/info` - Bot haqida ma'lumot

