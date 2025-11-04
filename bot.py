"""
Telegram Bot - Asosiy fayl
Bu fayl botning asosiy funksionalligini o'z ichiga oladi
"""

import telebot
import logging
import sqlite3
from pathlib import Path
from telebot import types
from config import BOT_TOKEN, BOT_SETTINGS, CHANNEL_USERNAME, ADMIN_USERNAME, ORDERS_CHAT_ID

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot obyektini yaratish
bot = telebot.TeleBot(BOT_TOKEN, parse_mode=BOT_SETTINGS.get("parse_mode"))

# Oddiy holat saqlash (registratsiya bosqichlari)
USER_STATE = {}
# DB fayli
DB_PATH = Path("users.db")

PRODUCTS = [
    {"name": "Titan", "price": "70 000", "emoji": "💥"},
    {"name": "britan", "price": "70 000", "emoji": "💥"},
    {"name": "atirgul", "price": "140 000", "emoji": "💥"},
    {"name": "7 shot (katta)", "price": "160 000", "emoji": "💥"},
    {"name": "chipah", "price": "140 000", "emoji": "💥"},
    {"name": "raketa", "price": "60 000", "emoji": "🚀"},
    {"name": "8 tali", "price": "160 000", "emoji": "🎆"},
    {"name": "mega", "price": "120 000", "emoji": "☄️"},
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

def product_title(p: dict) -> str:
    return f"{p['emoji']} {p['name']} — {p['price']}"

def products_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    for idx, p in enumerate(PRODUCTS):
        kb.add(types.InlineKeyboardButton(product_title(p), callback_data=f"prod:{idx}"))
    return kb

def quantity_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=3)
    buttons = [types.InlineKeyboardButton(str(n), callback_data=f"qty:{n}") for n in [1, 2, 3, 5, 10]]
    kb.add(*buttons)
    kb.add(types.InlineKeyboardButton("Bekor qilish", callback_data="cancel"))
    return kb


def main_menu_keyboard() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🛍 Tovarlar", "ℹ️ Ma'lumotlarim")
    kb.row("📞 Admin")
    return kb

def send_main_menu(chat_id: int):
    bot.send_message(chat_id, "Asosiy menyu:", reply_markup=main_menu_keyboard())


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            phone TEXT,
            region TEXT,
            telegram_username TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def get_user(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT user_id, name, phone, region, telegram_username FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row


def upsert_user(user_id: int, name=None, phone=None, region=None, username=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,))
    if cur.fetchone():
        cur.execute(
            "UPDATE users SET name=COALESCE(?, name), phone=COALESCE(?, phone), region=COALESCE(?, region), telegram_username=COALESCE(?, telegram_username) WHERE user_id=?",
            (name, phone, region, username, user_id),
        )
    else:
        cur.execute(
            "INSERT INTO users(user_id, name, phone, region, telegram_username) VALUES(?,?,?,?,?)",
            (user_id, name, phone, region, username),
        )
    conn.commit()
    conn.close()


@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Start va help buyruqlarini qayta ishlash"""
    try:
        init_db()

        # Kanalga obuna tekshirish
        try:
            member = bot.get_chat_member(CHANNEL_USERNAME, message.from_user.id)
            if member.status in ("left", "kicked"):
                bot.reply_to(
                    message,
                    f"Iltimos, kanalga obuna bo'ling: {CHANNEL_USERNAME}\nObuna bo'lgach /start yuboring.",
                )
                return
        except Exception:
            bot.reply_to(message, f"Obuna tekshirishda xatolik. Kanal: {CHANNEL_USERNAME}")
            return

        # DB da bor-yo'qligini tekshirish
        row = get_user(message.from_user.id)
        if row is None:
            USER_STATE[message.from_user.id] = "waiting_name"
            bot.reply_to(
                message,
                "👋 Xush kelibsiz! Avval ro'yxatdan o'tamiz.\n\nIsmingizni kiriting:",
            )
        else:
            bot.reply_to(
                message,
                "✅ Siz ro'yxatdan o'tgansiz. Nima qilamiz?",
                reply_markup=main_menu_keyboard(),
            )
        logger.info(f"Foydalanuvchi {message.from_user.id} /start buyrug'ini yubordi")
    except Exception as e:
        logger.error(f"Xatolik yuz berdi: {e}")
        bot.reply_to(message, "❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")


@bot.message_handler(commands=['info'])
def send_info(message):
    """Foydalanuvchi saqlangan ma'lumotlari"""
    try:
        row = get_user(message.from_user.id)
        username_value = f"@{message.from_user.username}" if message.from_user.username else "Yo'q"
        if row:
            name = row[1] or "-"
            phone = row[2] or "-"
            region = row[3] or "-"
            info_text = (
                "ℹ️ Sizning ma'lumotlaringiz:\n\n"
                f"👤 Ism: {name}\n"
                f"📞 Telefon: {phone}\n"
                f"📍 Viloyat: {region}\n"
                f"📝 Username: {username_value}"
            )
        else:
            info_text = (
                "ℹ️ Ma'lumot topilmadi. /start bosib ro'yxatdan o'ting.\n"
                f"📝 Username: {username_value}"
            )
        bot.reply_to(message, info_text)
    except Exception as e:
        logger.error(f"Xatolik yuz berdi: {e}")
        bot.reply_to(message, "❌ Xatolik yuz berdi.")


@bot.message_handler(commands=['help'])
def send_help(message):
    try:
        bot.reply_to(message, f"Admin bilan bog'lanish: {ADMIN_USERNAME}")
    except Exception as e:
        logger.error(f"/help xatolik: {e}")


@bot.message_handler(commands=['id'])
def send_chat_id(message):
    try:
        bot.reply_to(message, f"chat_id: <code>{message.chat.id}</code>")
    except Exception as e:
        logger.error(f"/id xatolik: {e}")


@bot.message_handler(func=lambda message: True)
def echo_all(message):
    """Barcha xabarlarni qayta ishlash"""
    try:
        user_id = message.from_user.id
        state = USER_STATE.get(user_id)

        if state == "waiting_name":
            upsert_user(user_id, name=message.text.strip(), username=("@" + message.from_user.username) if message.from_user.username else None)
            # Telefon so'rash tugmasi
            kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            kb.add(types.KeyboardButton("📱 Raqamni yuborish", request_contact=True))
            USER_STATE[user_id] = "waiting_phone"
            bot.reply_to(message, "📱 Telefon raqamingizni yuboring:", reply_markup=kb)
            return

        if state == "waiting_region":
            upsert_user(user_id, region=message.text.strip())
            USER_STATE.pop(user_id, None)
            bot.reply_to(message, "✅ Ma'lumotlar saqlandi.", reply_markup=types.ReplyKeyboardRemove())
            bot.send_message(message.chat.id, "Quyidagi ro'yxatdan tovarni tanlang:", reply_markup=products_keyboard())
            return

        # Asosiy menyu tugmalari
        txt = (message.text or "").strip()
        if txt == "🛍 Tovarlar":
            bot.send_message(message.chat.id, "Quyidagi ro'yxatdan tovarni tanlang:", reply_markup=products_keyboard())
            return
        if txt == "ℹ️ Ma'lumotlarim":
            return send_info(message)
        if txt == "📞 Admin":
            return send_help(message)

        # Echo default
        bot.reply_to(message, f"📨 Siz yuborgan xabar: {message.text}")
        logger.info(f"Foydalanuvchi {user_id} xabar yubordi: {message.text}")
    except Exception as e:
        logger.error(f"Xatolik yuz berdi: {e}")
        bot.reply_to(message, "❌ Xatolik yuz berdi.")


@bot.message_handler(content_types=['contact'])
def handle_contact(message):
    try:
        user_id = message.from_user.id
        if USER_STATE.get(user_id) == "waiting_phone" and message.contact:
            upsert_user(user_id, phone=message.contact.phone_number)
            # Viloyat tanlash
            regions = [
                "Toshkent", "Sirdaryo", "Jizzax", "Samarqand", "Qashqadaryo",
                "Surxondaryo", "Farg'ona", "Namangan", "Andijon", "Navoiy",
                "Buxoro", "Xorazm", "Qoraqalpog'iston",
            ]
            kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            for r in regions:
                kb.add(types.KeyboardButton(r))
            USER_STATE[user_id] = "waiting_region"
            bot.reply_to(message, "📍 Viloyatingizni tanlang:", reply_markup=kb)
        else:
            bot.reply_to(message, "Iltimos, /start bilan boshlang.")
    except Exception as e:
        logger.error(f"Kontakt qabulida xatolik: {e}")


@bot.callback_query_handler(func=lambda c: c.data and c.data.startswith("prod:"))
def choose_product(callback_query):
    try:
        idx = int(callback_query.data.split(":")[1])
        USER_STATE[callback_query.from_user.id] = f"prod_selected:{idx}"
        bot.answer_callback_query(callback_query.id)
        bot.send_message(callback_query.from_user.id, f"Tanlandi: {product_title(PRODUCTS[idx])}\nMiqdorni tanlang:", reply_markup=quantity_keyboard())
    except Exception as e:
        logger.error(f"Mahsulot tanlashda xatolik: {e}")


@bot.callback_query_handler(func=lambda c: c.data in ("cancel",) or c.data.startswith("qty:"))
def choose_quantity(callback_query):
    try:
        state = USER_STATE.get(callback_query.from_user.id, "")
        if not state.startswith("prod_selected:"):
            bot.answer_callback_query(callback_query.id, text="Avval mahsulot tanlang")
            return
        idx = int(state.split(":")[1])
        if callback_query.data == "cancel":
            USER_STATE.pop(callback_query.from_user.id, None)
            bot.answer_callback_query(callback_query.id, text="Bekor qilindi")
            bot.send_message(callback_query.from_user.id, "Qayta tanlang:", reply_markup=products_keyboard())
            return
        qty = int(callback_query.data.split(":")[1])
        USER_STATE.pop(callback_query.from_user.id, None)

        # User ma'lumotlari
        row = get_user(callback_query.from_user.id)
        name = row[1] if row else callback_query.from_user.first_name
        phone = row[2] if row else ""
        region = row[3] if row else ""
        username = row[4] if row else ("@" + callback_query.from_user.username) if callback_query.from_user.username else ""

        p = PRODUCTS[idx]
        order_text = (
            "🛒 Yangi zakaz:\n\n"
            f"👤 {name} {username}\n"
            f"📞 {phone}\n"
            f"📍 {region}\n"
            f"🧾 Mahsulot: {p['name']}\n"
            f"💵 Narx: {p['price']}\n"
            f"🔢 Miqdor: {qty}"
        )

        bot.answer_callback_query(callback_query.id, text="Zakaz qabul qilindi")
        bot.send_message(callback_query.from_user.id, "✅ Zakaz qabul qilindi! To'lov masalasi bo'yicha admin bilan bog'laning: " + ADMIN_USERNAME)

        target = ORDERS_CHAT_ID if ORDERS_CHAT_ID else callback_query.from_user.id
        try:
            bot.send_message(target, order_text + f"\n\n👤 Admin: {ADMIN_USERNAME}")
        except Exception as e:
            logger.warning(f"Guruh/adminga yuborilmadi: {e}")

        bot.send_message(callback_query.from_user.id, "Yana tanlash uchun ro'yxat:", reply_markup=products_keyboard())
    except Exception as e:
        logger.error(f"Miqdor tanlashda xatolik: {e}")


def clear_webhook():
    """Webhook'ni tozalash - bu polling bilan ishlash uchun zarur"""
    try:
        bot.delete_webhook()
        logger.info("✅ Webhook muvaffaqiyatli tozalandi")
        return True
    except Exception as e:
        logger.warning(f"⚠️ Webhook tozalashda xatolik (bu odatda muammo emas): {e}")
        return False


def main():
    """Botni ishga tushirish"""
    try:
        logger.info("🤖 Bot ishga tushmoqda...")
        print("🤖 Bot ishga tushmoqda...")
        
        # Webhook'ni tozalash (polling uchun zarur)
        print("🔧 Webhook tozalanmoqda...")
        clear_webhook()
        
        print("✅ Bot tayyor va ishlayapti!")
        print("📱 Bot endi xabarlarni kutmoqda...")
        print("⚠️  Botni to'xtatish uchun Ctrl+C bosing\n")
        
        bot.infinity_polling(
            skip_pending=BOT_SETTINGS.get("skip_pending", True),
            timeout=20,
            long_polling_timeout=20
        )
    except telebot.apihelper.ApiTelegramException as e:
        if "409" in str(e) or "Conflict" in str(e):
            logger.error("❌ 409 xatolik: Boshqa bot instance'i ishlayapti yoki webhook o'rnatilgan")
            print("\n" + "="*60)
            print("❌ XATOLIK: 409 Conflict")
            print("="*60)
            print("\nMuammo:")
            print("  • Boshqa bot instance'i ishlayapti")
            print("  • Yoki webhook o'rnatilgan")
            print("\nYechim:")
            print("  1. Boshqa barcha bot instance'larini to'xtating")
            print("  2. Yoki bir necha soniya kutib qayta urinib ko'ring")
            print("  3. Agar muammo davom etsa, webhook'ni qo'lda tozalash:")
            print("     https://api.telegram.org/bot<8434920453:AAH-ST6xDleAXSVfLTUleAAQlF0Ag2uXb0E>/deleteWebhook")
            print("\n" + "="*60)
        else:
            logger.error(f"Telegram API xatolik: {e}")
            print(f"\n❌ Telegram API xatolik: {e}")
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi (foydalanuvchi tomonidan)")
        print("\n\n👋 Bot to'xtatildi. Xayr!")
    except Exception as e:
        logger.error(f"Botda kutilmagan xatolik: {e}")
        print(f"\n❌ Kutilmagan xatolik: {e}")
        print("Iltimos, xatolikni ko'rib chiqing va qayta urinib ko'ring.")


if __name__ == "__main__":
    main()
