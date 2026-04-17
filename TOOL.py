from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
import asyncio, json, random, threading, sqlite3
from flask import Flask, request

BOT_TOKEN = "8134235849:AAHgO7fVhRIhc2s6juXOGRcVfGW_kdSEH98"

BANK = "MB"
ACCOUNT_NO = "0857686091"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = Flask(__name__)

loop = None

user_balance = {}
user_buy = {}
user_deposit = {}

conn = sqlite3.connect("shop.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS deposits (
    code TEXT PRIMARY KEY,
    uid TEXT,
    amount INTEGER,
    status TEXT
)
""")
conn.commit()


def save_deposit(code, uid, amount):
    cur.execute(
        "INSERT OR REPLACE INTO deposits VALUES (?, ?, ?, ?)",
        (code, uid, amount, "pending")
    )
    conn.commit()


def get_deposit(code):
    cur.execute("SELECT uid, amount, status FROM deposits WHERE code=?", (code,))
    return cur.fetchone()


def mark_done(code):
    cur.execute("UPDATE deposits SET status='done' WHERE code=?", (code,))
    conn.commit()


menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💰 Nạp tiền"), KeyboardButton(text="🎮 Mua nick")],
        [KeyboardButton(text="💳 Số dư")]
    ],
    resize_keyboard=True
)

game_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎮 FLY88"), KeyboardButton(text="🎮 F168")],
        [KeyboardButton(text="🎮 CM88"), KeyboardButton(text="🎮 SC88")],
        [KeyboardButton(text="🎮 C168")],
        [KeyboardButton(text="🔙 Quay lại")]
    ],
    resize_keyboard=True
)


async def send_msg(uid, text):
    try:
        await bot.send_message(uid, text)
    except:
        pass


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or request.form.to_dict() or {}

    print("WEBHOOK RAW:", data)

    content = str(
        data.get("transferContent")
        or data.get("content")
        or data.get("description")
        or ""
    ).replace(" ", "").upper()

    amount = int(
        data.get("transferAmount")
        or data.get("amount")
        or 0
    )

    print("PARSED:", content, amount)

    if content.startswith("NAP"):
        code = content.replace("NAP", "")

        row = get_deposit(code)

        if row:
            uid, _, status = row

            if status != "done":
                user_balance[uid] = user_balance.get(uid, 0) + amount

                if loop:
                    asyncio.run_coroutine_threadsafe(
                        send_msg(uid, f"✅ Nạp thành công {amount} VND"),
                        loop
                    )

                mark_done(code)

    return "ok"


def run_web():
    app.run(host="0.0.0.0", port=5000)


@dp.message(F.text == "/start")
async def start(message: Message):
    uid = str(message.from_user.id)
    user_balance.setdefault(uid, 0)
    await message.answer("SHOP:", reply_markup=menu)


@dp.message(F.text == "💳 Số dư")
async def balance(message: Message):
    uid = str(message.from_user.id)
    await message.answer(str(user_balance.get(uid, 0)))


@dp.message(F.text == "💰 Nạp tiền")
async def nap(message: Message):
    user_deposit[str(message.from_user.id)] = True
    await message.answer("Nhập số tiền:")


@dp.message(F.text == "🎮 Mua nick")
async def buy_menu(message: Message):
    await message.answer("Chọn game:", reply_markup=game_menu)


@dp.message(F.text.in_(["🎮 FLY88","🎮 F168","🎮 CM88","🎮 SC88","🎮 C168"]))
async def choose_game(message: Message):
    uid = str(message.from_user.id)
    game = message.text.replace("🎮 ", "")
    user_buy[uid] = {"game": game}
    await message.answer(f"{game}\nNhập số lượng:")


@dp.message()
async def flow(message: Message):
    uid = str(message.from_user.id)
    text = message.text

    if uid in user_deposit:
        if text.isdigit():
            amount = int(text)
            code = str(random.randint(100000, 999999))

            save_deposit(code, uid, amount)

            content = f"NAP{code}"
            qr = f"https://img.vietqr.io/image/{BANK}-{ACCOUNT_NO}-compact.png?amount={amount}&addInfo={content}"

            await message.answer_photo(photo=qr, caption=content)

            del user_deposit[uid]
        return

    if uid in user_buy:
        if text.isdigit():
            await message.answer("Chức năng mua nick chưa gắn data")
            del user_buy[uid]
        return


@dp.message(F.text == "🔙 Quay lại")
async def back(message: Message):
    await message.answer("SHOP:", reply_markup=menu)


async def main():
    global loop
    loop = asyncio.get_running_loop()
    threading.Thread(target=run_web, daemon=True).start()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())