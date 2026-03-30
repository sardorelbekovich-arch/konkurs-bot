import asyncio
import sqlite3
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand

# --- SOZLAMALAR ---
API_TOKEN = '8693433505:AAF-hWRipRZ_DadK026pddLiem1_g5i8hT4'
CHANNEL_ID = '@Norwezbs' 
ADMIN_IDS = [6301175433, 7380688795] 

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- MA'LUMOTLAR BAZASI BILAN ISHLASH ---
def init_db():
    conn = sqlite3.connect('konkurs.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT)''')
    conn.commit()
    conn.close()

def add_user(user_id, username):
    conn = sqlite3.connect('konkurs.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)', (user_id, username))
    conn.commit()
    conn.close()

def get_users():
    conn = sqlite3.connect('konkurs.db')
    cursor = conn.cursor()
    cursor.execute('SELECT username, user_id FROM users')
    users = cursor.fetchall()
    conn.close()
    return users

# --- MENYU BUYRUQLARINI O'RNATISH ---
async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Botni ishga tushirish"),
        BotCommand(command="list", description="Qatnashchilar ro'yxati (Adminlar uchun)"),
        BotCommand(command="winner", description="G'olibni aniqlash (Adminlar uchun)")
    ]
    await bot.set_my_commands(commands)

# --- TUGMALAR ---
def check_markup():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Kanalga obuna bo'lish", url="https://t.me/Norwezbs")],
        [InlineKeyboardButton(text="Obunani tekshirish ✅", callback_data="check_sub")]
    ])

# --- BOT BUYRUQLARI ---

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer(
        f"Assalomu alaykum, {message.from_user.full_name}!\n"
        f"**AVAZBEK'S KONKURS** botiga xush kelibsiz.\n\n"
        f"Konkursda qatnashish uchun quyidagi kanalga obuna bo'ling va tekshirish tugmasini bosing:",
        reply_markup=check_markup()
    )

@dp.callback_query(F.data == "check_sub")
async def check_subscription(call: types.CallbackQuery):
    user_id = call.from_user.id
    username = f"@{call.from_user.username}" if call.from_user.username else f"ID: {user_id}"
    
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        
        if member.status in ["member", "administrator", "creator"]:
            # Bazada bor-yo'qligini tekshirish
            users = get_users()
            user_exists = any(user[1] == user_id for user in users)
            
            if not user_exists:
                add_user(user_id, username)
                await call.message.edit_text("✅ Tabriklaymiz! Siz muvaffaqiyatli ro'yxatdan o'tdingiz va konkurs qatnashchisiga aylandingiz.")
            else:
                await call.answer("Siz allaqachon ro'yxatda borsiz!", show_alert=True)
        else:
            await call.answer("Siz hali kanalga a'zo emassiz! Iltimos, obuna bo'ling.", show_alert=True)
            
    except Exception:
        await call.answer("Xatolik! Botni kanalga admin qilib qo'shganingizni tekshiring.", show_alert=True)

@dp.message(Command("list"))
async def show_participants(message: types.Message):
    if message.from_user.id in ADMIN_IDS:
        users = get_users()
        if not users:
            await message.answer("Hozircha qatnashchilar yo'q.")
        else:
            text = "🏆 **Konkurs qatnashchilari ro'yxati:**\n\n"
            for i, user in enumerate(users, 1):
                text += f"{i}. {user[0]} (ID: {user[1]})\n"
            await message.answer(text)
    else:
        await message.answer("❌ Bu buyruq faqat adminlar uchun mo'ljallangan!")

@dp.message(Command("winner"))
async def pick_winner(message: types.Message):
    if message.from_user.id in ADMIN_IDS:
        users = get_users()
        if not users:
            await message.answer("G'olibni aniqlash uchun qatnashchilar yetarli emas.")
            return

        # Argument orqali necha kishi tanlanishini aniqlash (masalan: /winner 3)
        args = message.text.split()
        count = int(args[1]) if len(args) > 1 and args[1].isdigit() else 1
        count = min(count, len(users))

        winners = random.sample(users, count)
        
        text = f"🎉 **KONKURS G'OLIBLARI ANIQ LANDI!** 🎉\n\n"
        for i, winner in enumerate(winners, 1):
            text += f"{i}-o'rin: {winner[0]} (ID: {winner[1]})\n"
        
        text += "\nTabriklaymiz! ✨"
        await message.answer(text)
    else:
        await message.answer("❌ Bu buyruq faqat adminlar uchun mo'ljallangan!")

# --- ISHGA TUSHIRISH ---
async def main():
    init_db() # Ma'lumotlar bazasini faollashtirish
    await set_commands(bot) # Menyu buyruqlarini Telegramga yuborish
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())