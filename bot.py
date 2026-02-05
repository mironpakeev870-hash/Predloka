import asyncio
import time
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.enums import ParseMode

TOKEN = "ВСТАВЬ_СЮДА_TOKEN"
ADMINS = {123456789}  # ← ТВОЙ TELEGRAM ID

bot = Bot(TOKEN, parse_mode=ParseMode.HTML)
dp = Dispatcher()

last_message_time = {}
blocked_users = set()
username_to_id = {}


def is_admin(user_id: int) -> bool:
    return user_id in ADMINS


@dp.message()
async def handle_messages(message: types.Message):
    user = message.from_user

    # админов не обрабатываем
    if is_admin(user.id):
        return

    if not user.username:
        return

    username = user.username.lower()

    if username in blocked_users:
        return

    now = time.time()
    last = last_message_time.get(user.id, 0)
    if now - last < 60:
        return

    last_message_time[user.id] = now
    username_to_id[username] = user.id

    text = (
        "📩 <b>Новое сообщение</b>\n\n"
        f"<b>От:</b> @{user.username}\n"
        f"<b>ID:</b> <code>{user.id}</code>\n\n"
        f"{message.text}"
    )

    for admin in ADMINS:
        await bot.send_message(admin, text)


@dp.message(Command("m"))
async def admin_reply(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        return

    username = parts[1].replace("@", "").lower()
    text = parts[2]

    user_id = username_to_id.get(username)
    if not user_id:
        await message.answer("❌ Пользователь не найден")
        return

    await bot.send_message(user_id, text)
    await message.answer(f"✅ Ответ отправлен @{username}")


@dp.message(Command("block"))
async def block_user(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    parts = message.text.split()
    if len(parts) < 2:
        return

    username = parts[1].replace("@", "").lower()
    blocked_users.add(username)
    await message.answer(f"🚫 @{username} заблокирован")


@dp.message(Command("unblock"))
async def unblock_user(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    parts = message.text.split()
    if len(parts) < 2:
        return

    username = parts[1].replace("@", "").lower()
    blocked_users.discard(username)
    await message.answer(f"✅ @{username} разблокирован")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
