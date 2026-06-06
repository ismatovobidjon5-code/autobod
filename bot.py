import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio

# ===================== SOZLAMALAR =====================
BOT_TOKEN = "8649301780:AAFdKAHRwArZ1V-2Ws20Px3Tmbl0wLoouBI"
YUK_USTA_ID = 345400534
ENGIL_USTA_ID = 7678681368
# ======================================================

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class Form(StatesGroup):
    mashina_turi = State()
    mashina_modeli = State()
    vin_kod = State()
    telefon = State()
    savol = State()


@dp.message(CommandStart())
async def start(message: types.Message, state: FSMContext):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚛 Yuk mashinasi")],
            [KeyboardButton(text="🚗 Engil mashina")]
        ],
        resize_keyboard=True
    )
    await state.set_state(Form.mashina_turi)
    await message.answer(
        "🔧 *Avto Ehtiyot Qismlar Do'koniga xush kelibsiz!*\n\n"
        "Sizga tezda yordam beramiz.\n"
        "Qaysi turdagi mashina uchun ehtiyot qism kerak?",
        parse_mode="Markdown",
        reply_markup=keyboard
    )


@dp.message(Form.mashina_turi, F.text.in_(["🚛 Yuk mashinasi", "🚗 Engil mashina"]))
async def mashina_tanlandi(message: types.Message, state: FSMContext):
    await state.update_data(mashina_turi=message.text)
    await state.set_state(Form.mashina_modeli)
    await message.answer(
        "📋 *Mashina modeli va yilini kiriting:*\n\n"
        "Misol: _Toyota Camry 2020_ yoki _KamAZ 2018_",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


@dp.message(Form.mashina_modeli)
async def mashina_modeli_olindi(message: types.Message, state: FSMContext):
    await state.update_data(mashina_modeli=message.text)
    await state.set_state(Form.vin_kod)
    await message.answer(
        "🔍 *VIN kodni kiriting:*\n\n"
        "VIN kod — 17 ta belgi.\n"
        "Odatda texnik pasport yoki old oynaning pastki qismida yozilgan.\n\n"
        "Misol: _1HGBH41JXMN109186_\n\n"
        "❓ VIN kod topilmasa /skip yozing",
        parse_mode="Markdown"
    )


@dp.message(Form.vin_kod)
async def vin_olindi(message: types.Message, state: FSMContext):
    vin = message.text if message.text != "/skip" else "Ko'rsatilmadi"
    await state.update_data(vin_kod=vin)
    await state.set_state(Form.telefon)
    await message.answer(
        "📞 *Telefon raqamingizni kiriting:*\n\n"
        "Misol: _+998901234567_",
        parse_mode="Markdown"
    )


@dp.message(Form.telefon)
async def telefon_olindi(message: types.Message, state: FSMContext):
    await state.update_data(telefon=message.text)
    await state.set_state(Form.savol)
    await message.answer(
        "🔧 *Qanday ehtiyot qism kerakligini yozing:*\n\n"
        "Iloji boricha aniq yozing — tezroq topib beramiz.\n\n"
        "Misol: _old chap tormoz disk_ yoki _generator kamarı_",
        parse_mode="Markdown"
    )


@dp.message(Form.savol)
async def savol_olindi(message: types.Message, state: FSMContext):
    data = await state.get_data()
    mashina_turi = data.get("mashina_turi")
    mashina_modeli = data.get("mashina_modeli")
    vin_kod = data.get("vin_kod")
    telefon = data.get("telefon")
    savol = message.text

    mijoz_ismi = message.from_user.full_name
    mijoz_username = f"@{message.from_user.username}" if message.from_user.username else "Username yo'q"
    mijoz_id = message.from_user.id

    usta_xabar = (
        f"🆕 *YANGI SO'ROV!*\n"
        f"{'─' * 30}\n"
        f"👤 Mijoz: {mijoz_ismi}\n"
        f"📱 Username: {mijoz_username}\n"
        f"📞 Telefon: {telefon}\n"
        f"{'─' * 30}\n"
        f"🚗 Mashina turi: {mashina_turi}\n"
        f"📋 Model va yil: {mashina_modeli}\n"
        f"🔍 VIN kod: {vin_kod}\n"
        f"{'─' * 30}\n"
        f"🔧 Kerakli qism:\n{savol}\n"
        f"{'─' * 30}\n"
        f"💬 Mijozga javob: tg://user?id={mijoz_id}"
    )

    if mashina_turi == "🚛 Yuk mashinasi":
        await bot.send_message(YUK_USTA_ID, usta_xabar, parse_mode="Markdown")
    else:
        await bot.send_message(ENGIL_USTA_ID, usta_xabar, parse_mode="Markdown")

    await message.answer(
        "✅ *So'rovingiz qabul qilindi!*\n\n"
        "Ustamiz sizning ma'lumotlaringizni ko'rib chiqmoqda.\n"
        "⏱ Javob vaqti: *5-15 daqiqa*\n\n"
        "Agar shoshilinch bo'lsa, bevosita qo'ng'iroq qiling.\n\n"
        "🔄 Yana so'rov yuborish uchun /start bosing",
        parse_mode="Markdown"
    )

    await state.clear()


@dp.message(Form.mashina_turi)
async def noto_gri_tanlov(message: types.Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚛 Yuk mashinasi")],
            [KeyboardButton(text="🚗 Engil mashina")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "Iltimos, quyidagi tugmalardan birini tanlang 👇",
        reply_markup=keyboard
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
