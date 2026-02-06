import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# --- SOZLAMALAR ---
# Render'da Environment Variables qismiga BOT_TOKEN qo'shishni unutmang
BOT_TOKEN = os.getenv("BOT_TOKEN", "8493482356:AAEM7VuQ3ONhNTZBKE7HDt4SkyShv7rkwh0")
ADMIN_ID = 8478371721  # O'zingizning ID raqamingiz

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_results = {}

class QuizState(StatesGroup):
    waiting_for_name = State()
    idx = State()

# --- KATALOG ---
CATALOG = {
    "HP": "1. HP Victus i5 13420 (16/512GB) - $850\n2. HP 15 FD0498NIA (16/512GB) - $600",
    "Lenovo": "1. Lenovo Loq i5 12450 (12/512GB) - $780\n2. Lenovo ThinkBook Core-5 - $720",
    "Asus": "1. Asus Tuf R7 7435 (16/512GB) - $950\n2. Asus Vivobook i3 N305 - $450",
    "MSI": "1. MSI Cyborg Ultra-7 (RTX 5050) - $1100"
}

# --- SAVOLLAR (30 TA) ---
QUESTIONS = [
    {"q": "MSI CYBORG ULTRA-7 noutbukining asosiy ustunligi nimada?", "o": ["Sensorli ekran", "RTX 5050 8GB videokartasi", "Eng arzon narx", "Faqat ofis ishlari"], "a": "RTX 5050 8GB videokartasi"},
    {"q": "Lenovo Loq i5 12450 modelida necha GB operativ xotira (RAM) mavjud?", "o": ["8GB", "16GB", "12GB", "4GB"], "a": "12GB"},
    {"q": "HP Victus i5 13420 (16/512) modeli nima uchun montajchilarga tavsiya etiladi?", "o": ["Ekrani kichikligi uchun", "16GB RAM va RTX 3050 borligi uchun", "Videokartasi yo'qligi uchun", "Faqat dars uchun"], "a": "16GB RAM va RTX 3050 borligi uchun"},
    {"q": "HP VICTUS I5 13420 (8/512) modelidagi videokarta hajmi qancha?", "o": ["4GB", "6GB", "8GB", "2GB"], "a": "6GB"},
    {"q": "Asus Tuf R7 7435 noutbukida qaysi brend protsessori o'rnatilgan?", "o": ["Intel", "AMD (Ryzen)", "Apple", "Celeron"], "a": "AMD (Ryzen)"},
    {"q": "Dell i5 13450 modelining asosiy xarakteristikasi nima?", "o": ["Faqat uy uchun", "i5 protsessor va RTX 3050 videokarta", "RTX 5050 videokarta", "Sensorli ekran"], "a": "i5 protsessor va RTX 3050 videokarta"},
    {"q": "RAZER B15A I7 modelining videokartasi qaysi?", "o": ["RTX 3050", "RTX 2070S 8GB", "MX450", "Intel UHD"], "a": "RTX 2070S 8GB"},
    {"q": "LENOVO S7 i5-12500H modelining RAM va SSD ko'rsatkichlari qanday?", "o": ["8/256GB", "4/512GB", "16/512GB", "12/256GB"], "a": "16/512GB"},
    {"q": "HP 15 FD0498NIA modelining asosiy maqsadi nima?", "o": ["Og'ir o'yinlar", "Ko'p vazifali ofis ishlari (16GB RAM)", "Faqat kino ko'rish", "3D render"], "a": "Ko'p vazifali ofis ishlari (16GB RAM)"},
    {"q": "LENOVO THINKBOOK CORE-5 noutbuki qaysi sinfga kiradi?", "o": ["Budjet", "Biznes klass", "Gaming", "Sensorli"], "a": "Biznes klass"},
    {"q": "LENOVO I-5 1335G7 noutbukining xotira hajmi qancha?", "o": ["4/256GB", "8/512GB", "16/1TB", "8/256GB"], "a": "8/512GB"},
    {"q": "ACER ASPIRE LITE I5-1334U modeli haqida qaysi fikr to'g'ri?", "o": ["Bu o'yin noutbuki", "8/512GB li universal i5 model", "Faqat 4GB RAMga ega", "Ekrani sensorli"], "a": "8/512GB li universal i5 model"},
    {"q": "Acer R5 7520 touch modelining ajralib turuvchi jihati nima?", "o": ["Eng kuchli videokarta", "Sensorli ekran (Touch)", "16GB RAM", "RTX 4050"], "a": "Sensorli ekran (Touch)"},
    {"q": "HUAWEI MATE BOOK I3-1215U xotirasi qancha?", "o": ["8/256GB", "8/512GB", "16/512GB", "4/256GB"], "a": "8/512GB"},
    {"q": "HP i51235 modeli qaysi protsessor bilan ishlaydi?", "o": ["i3-1215U", "i5-1235", "Ultra-7", "Ryzen 7"], "a": "i5-1235"},
    {"q": "Asus vivobook i3 n305 (8/256) modelining o'ziga xosligi nimada?", "o": ["Tezkor 8-yadroli i3 chipi va 8GB RAM", "O'yinlar uchun RTX", "Metall korpus", "Sensorli ekran"], "a": "Tezkor 8-yadroli i3 chipi va 8GB RAM"},
    {"q": "Lenovo i3 1115 (4/256) modelida qaysi videokarta bor?", "o": ["RTX 3050", "MX450", "RTX 5050", "Intel Iris Xe"], "a": "MX450"},
    {"q": "Hp atlon 7120 noutbuki kimlar uchun mo'ljallangan?", "o": ["Dizaynerlar", "Minimal budjetli foydalanuvchilar", "Geymerlar", "Arxivchilar"], "a": "Minimal budjetli foydalanuvchilar"},
    {"q": "ASUS E1504G I3-N305 noutbukida RAM hajmi qancha?", "o": ["8GB", "4GB", "12GB", "16GB"], "a": "4GB"},
    {"q": "ACER A315-58-34X modelida SSD hajmi qancha?", "o": ["512GB", "256GB", "128GB", "1TB"], "a": "256GB"},
    {"q": "Ro'yxatdagi eng kuchli noutbuk qaysi?", "o": ["Razer B15A", "MSI Cyborg Ultra-7", "Lenovo S7", "HP Victus i5"], "a": "MSI Cyborg Ultra-7"},
    {"q": "Sensorli ekranli Acer modelining protsessori qaysi?", "o": ["i5-1334U", "Ryzen 5 7520", "i3-N305", "i7-10850H"], "a": "Ryzen 5 7520"},
    {"q": "Lenovo IdeaCentre i3 nima?", "o": ["O'yin noutbuki", "Statsionar (Desktop) kompyuter", "Planshet", "Ultra-buk"], "a": "Statsionar (Desktop) kompyuter"},
    {"q": "Qaysi modelda 12GB RAM mavjud?", "o": ["MSI Cyborg", "Lenovo Loq i5 12450", "HP Victus", "Acer Aspire Lite"], "a": "Lenovo Loq i5 12450"},
    {"q": "HP 15 FD0499NIA modelining RAMi qancha?", "o": ["16GB", "8GB", "4GB", "12GB"], "a": "8GB"},
    {"q": "Asus vivobook i3 n305 va Hp i3 n305 o'xshashligi nima?", "o": ["RTX videokarta", "8/256GB va bir xil protsessor", "Sensorli", "16GB RAM"], "a": "8/256GB va bir xil protsessor"},
    {"q": "ACER EX215-54-3673 modeli qaysi protsessorda ishlaydi?", "o": ["i3-N305", "i3-1115G4", "i5-1235", "Ryzen 5"], "a": "i3-1115G4"},
    {"q": "RAZER B15A I7 necha GB videoxotiraga (VRAM) ega?", "o": ["4GB", "6GB", "8GB", "2GB"], "a": "8GB"},
    {"q": "ASUS i3 1215 4/256 noutbuki qaysi toifaga kiradi?", "o": ["Professional", "Budjet/Boshlang'ich", "Gaming", "Biznes"], "a": "Budjet/Boshlang'ich"},
    {"q": "Sotuvchi mijozga noutbuk tavsiya qilishda nimaga qarashi kerak?", "o": ["Faqat rangiga", "Mijoz ehtiyoji va ichki quvvatiga", "Faqat narxiga", "Og'irligiga"], "a": "Mijoz ehtiyoji va ichki quvvatiga"},
]

# --- RENDER UCHUN WEB SERVER ---
async def handle(request):
    return web.Response(text="Bot is running!")

app = web.Application()
app.router.add_get("/", handle)

# --- MENU ---
def main_menu(user_id):
    builder = ReplyKeyboardBuilder()
    builder.button(text="💻 Noutbuklar Katalogi")
    builder.button(text="🧠 Bilimingizni tekshiring")
    if user_id == ADMIN_ID:
        builder.button(text="📊 Statistika (Admin)")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Xush kelibsiz! Kerakli bo'limni tanlang:", reply_markup=main_menu(message.from_user.id))

@dp.message(F.text == "💻 Noutbuklar Katalogi")
async def show_catalog(message: types.Message):
    builder = InlineKeyboardBuilder()
    for brand in CATALOG.keys():
        builder.button(text=brand, callback_data=f"brand_{brand}")
    builder.adjust(2)
    await message.answer("Brendni tanlang:", reply_markup=builder.as_markup())

@dp.callback_query(F.data.startswith("brand_"))
async def brand_info(callback: types.CallbackQuery):
    brand = callback.data.split("_")[1]
    await callback.message.answer(f"📦 **{brand} modellari:**\n\n{CATALOG[brand]}")
    await callback.answer()

@dp.message(F.text == "🧠 Bilimingizni tekshiring")
async def start_quiz(message: types.Message, state: FSMContext):
    await message.answer("Ism va familiyangizni kiriting:")
    await state.set_state(QuizState.waiting_for_name)

@dp.message(QuizState.waiting_for_name)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text, score=0, idx=0)
    await message.answer(f"Rahmat, {message.text}! Har bir savolga 30 soniya beriladi. Omad!")
    await send_next_question(message, state)

async def send_next_question(message, state: FSMContext):
    data = await state.get_data()
    idx = data['idx']
    
    if idx >= len(QUESTIONS):
        name, score = data['name'], data['score']
        user_results[message.chat.id] = {"name": name, "score": score}
        await message.answer(f"🏁 Test tugadi!\n👤 Nomzod: {name}\n✅ Natija: {score}/30")
        await state.clear()
        return

    q = QUESTIONS[idx]
    builder = InlineKeyboardBuilder()
    for o in q['o']:
        builder.button(text=o, callback_data=f"ans_{idx}_{o}")
    builder.adjust(1)

    await message.answer(f"❓ {idx+1}-savol:\n{q['q']}\n\n⏱ Vaqt: 30 soniya", reply_markup=builder.as_markup())
    
    await asyncio.sleep(30)
    
    current_data = await state.get_data()
    if current_data.get('idx') == idx:
        await message.answer(f"⏰ Vaqt tugadi! Keyingi savolga o'tamiz.")
        await state.update_data(idx=idx + 1)
        await send_next_question(message, state)

@dp.callback_query(F.data.startswith("ans_"))
async def handle_answer(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    q_idx_in_call = int(callback.data.split("_")[1])
    
    if data['idx'] != q_idx_in_call:
        await callback.answer("Bu savolning vaqti tugagan!", show_alert=True)
        return

    selected_ans = callback.data.split("_", 2)[2]
    correct_ans = QUESTIONS[data['idx']]['a']
    
    score = data['score']
    if selected_ans == correct_ans:
        score += 1
        await callback.answer("To'g'ri! ✅")
    else:
        await callback.answer("Noto'g'ri! ❌")

    await state.update_data(score=score, idx=data['idx'] + 1)
    await callback.message.delete()
    await send_next_question(callback.message, state)

@dp.message(F.text == "📊 Statistika (Admin)")
async def show_stats(message: types.Message):
    if message.from_user.id != ADMIN_ID: return
    if not user_results:
        await message.answer("Hozircha natijalar yo'q.")
        return
    res = "📊 **Natijalar:**\n\n"
    for uid, data in user_results.items():
        res += f"👤 {data['name']}: {data['score']}/30 ball\n"
    await message.answer(res, parse_mode="Markdown")

async def main():
    # Render portini eshitish
    port = int(os.environ.get("PORT", 10000))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")