"""
Aiogram asosidagi bot: foydalanuvchi ma'lumotlarini yig'ish, obuna tekshirish,
tovar tanlash va buyurtmani adminga/guruhga yuborish.
"""

import logging
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

from config import BOT_TOKEN, CHANNEL_USERNAME, ADMIN_USERNAME, ORDERS_CHAT_ID
from db import init_db, get_user, upsert_user
from keyboards import contact_keyboard, regions_keyboard, products_keyboard, quantity_keyboard
from products import PRODUCTS, format_product_title


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher(bot, storage=MemoryStorage())


class Registration(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_region = State()


class OrderState(StatesGroup):
    waiting_for_product = State()
    waiting_for_quantity = State()


async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status not in ("left", "kicked")
    except Exception as e:
        logger.warning(f"Subscription check failed: {e}")
        # Agar kanal yopiq bo'lsa yoki botning huquqi bo'lmasa — davom etmaymiz
        return False


@dp.message_handler(commands=["start", "help"])
async def cmd_start(message: types.Message, state: FSMContext):
    init_db()

    # Obuna tekshirish
    is_sub = await check_subscription(message.from_user.id)
    if not is_sub:
        await message.answer(
            f"Iltimos, kanalga obuna bo'ling: {CHANNEL_USERNAME}\n"
            f"Obuna bo'lgach /start bosing."
        )
        return

    # Foydalanuvchini DB dan tekshirish
    user = get_user(message.from_user.id)
    if not user:
        await message.answer("Salom! Iltimos, ismingizni kiriting:")
        await Registration.waiting_for_name.set()
    else:
        await message.answer(
            f"Xush kelibsiz, {user['name']}! Sizning ma’lumotlaringiz saqlangan.\n"
            f"Buyurtma berish uchun tovarlarni tanlang:",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await message.answer("Quyidagi ro'yxatdan tovarni tanlang:", reply_markup=products_keyboard())
        await OrderState.waiting_for_product.set()


@dp.message_handler(state=Registration.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    name = message.text.strip()
    await state.update_data(name=name)
    await message.answer("Telefon raqamingizni yuboring yoki tugmadan foydalaning:", reply_markup=contact_keyboard())
    await Registration.waiting_for_phone.set()


@dp.message_handler(content_types=types.ContentTypes.CONTACT, state=Registration.waiting_for_phone)
async def process_phone_contact(message: types.Message, state: FSMContext):
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await message.answer("Viloyatingizni tanlang:", reply_markup=regions_keyboard())
    await Registration.waiting_for_region.set()


@dp.message_handler(state=Registration.waiting_for_phone)
async def process_phone_text(message: types.Message, state: FSMContext):
    phone = message.text.strip()
    await state.update_data(phone=phone)
    await message.answer("Viloyatingizni tanlang:", reply_markup=regions_keyboard())
    await Registration.waiting_for_region.set()


@dp.message_handler(state=Registration.waiting_for_region)
async def process_region(message: types.Message, state: FSMContext):
    region = message.text.strip()
    data = await state.get_data()
    upsert_user(
        user_id=message.from_user.id,
        name=data.get("name"),
        phone=data.get("phone"),
        region=region,
        username=("@" + message.from_user.username) if message.from_user.username else None,
    )
    await message.answer("Ma'lumotlaringiz saqlandi. Endi tovarni tanlang:", reply_markup=types.ReplyKeyboardRemove())
    await message.answer("Quyidagi ro'yxatdan tovarni tanlang:", reply_markup=products_keyboard())
    await OrderState.waiting_for_product.set()


@dp.message_handler(commands=["id"])
async def chat_id_cmd(message: types.Message):
    # Guruhda yoki shaxsiy chatda ishlaydi
    await message.answer(f"chat_id: <code>{message.chat.id}</code>")


@dp.callback_query_handler(lambda c: c.data and c.data.startswith("prod:"), state=OrderState.waiting_for_product)
async def select_product(callback_query: types.CallbackQuery, state: FSMContext):
    idx = int(callback_query.data.split(":")[1])
    product = PRODUCTS[idx]
    await state.update_data(selected_index=idx)
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(callback_query.from_user.id, f"Tanlangan: {format_product_title(product)}\nMiqdorni tanlang:", reply_markup=quantity_keyboard())
    await OrderState.waiting_for_quantity.set()


@dp.callback_query_handler(lambda c: c.data in ("cancel",) or c.data.startswith("qty:"), state=OrderState.waiting_for_quantity)
async def select_quantity(callback_query: types.CallbackQuery, state: FSMContext):
    if callback_query.data == "cancel":
        await bot.answer_callback_query(callback_query.id, text="Bekor qilindi")
        await bot.send_message(callback_query.from_user.id, "Tovarni qaytadan tanlang:", reply_markup=products_keyboard())
        await OrderState.waiting_for_product.set()
        return

    qty = int(callback_query.data.split(":")[1])
    data = await state.get_data()
    idx = data.get("selected_index", 0)
    product = PRODUCTS[idx]

    user = get_user(callback_query.from_user.id)
    name = user["name"] if user else callback_query.from_user.full_name
    phone = user.get("phone") if user else ""
    region = user.get("region") if user else ""
    username = user.get("telegram_username") if user else ("@" + callback_query.from_user.username) if callback_query.from_user.username else ""

    order_text = (
        "🛒 Yangi buyurtma:\n\n"
        f"👤 {name} {username}\n"
        f"📞 {phone}\n"
        f"📍 {region}\n"
        f"🧾 Mahsulot: {product['name']}\n"
        f"💵 Narx: {product['price']}\n"
        f"🔢 Miqdor: {qty}\n"
    )

    await bot.answer_callback_query(callback_query.id, text="Buyurtma qabul qilindi")
    await bot.send_message(callback_query.from_user.id, "✅ Zakaz qabul qilindi! Tez orada bog'lanamiz.")

    # Buyurtmani admin/guruhga yuborish
    target = ORDERS_CHAT_ID if ORDERS_CHAT_ID else callback_query.from_user.id
    try:
        await bot.send_message(target, order_text + f"\n👤 Admin: {ADMIN_USERNAME}")
    except Exception as e:
        logger.warning(f"Admin/guruhga yuborilmadi: {e}")

    # Qayta tanlash uchun menyu
    await bot.send_message(callback_query.from_user.id, "Yana bir tovar tanlaysizmi?", reply_markup=products_keyboard())
    await OrderState.waiting_for_product.set()


if __name__ == "__main__":
    init_db()
    executor.start_polling(dp, skip_updates=True)


