import re
import requests
import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from dotenv import load_dotenv

# .env fayldan tokenni o'qish
load_dotenv()
API_TOKEN = os.getenv("BOT_TOKEN") or "SIZNING_BOT_TOKEN"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# IPv4 regex (matndan izlash uchun)
ip_pattern = r"(?:[0-9]{1,3}\.){3}[0-9]{1,3}"

# IP -> ASN, ISP, Country olish
def get_asn_isp(ip):
    url = f"http://ip-api.com/json/{ip}?fields=status,country,isp,as,query"
    return requests.get(url).json()

# Guruh chatida IPni aniqlash
async def extract_ip(message: Message):
    bot_username = (await bot.get_me()).username
    text = ""

    # 1️⃣ Reply orqali yuborilgan xabar
    #if message.reply_to_message and message.reply_to_message.text:
    #    text = message.reply_to_message.text
    # 2️⃣ /check komandasi bilan birga yozilgan IP
    if message.text and message.text.startswith("/check"):
        text = message.text.replace(f"@{bot_username}", "").replace("/check", "").strip()
    # 3️⃣ @mention orqali yuborilgan matn
    elif message.text and f"@{bot_username}" in message.text:
        text = message.text.replace(f"@{bot_username}", "").strip()
    # 4️⃣ Oddiy matn
    elif message.text:
        text = message.text.strip()
    else:
        return None

    # Matndan IPni izlash
    match = re.search(ip_pattern, text)
    return match.group(0) if match else None

# Yagona handler: /check, quote reply, @mention, oddiy matn
@dp.message()
async def check_ip_handler(message: Message):
    if message.chat.type not in ["group", "supergroup"]:
        return  # Faqat guruh chatlarida ishlash

    ip_text = await extract_ip(message)
    if not ip_text:
        await message.reply("❌ Noto‘g‘ri yoki IP topilmadi.")
        return

    data = get_asn_isp(ip_text)
    if data.get("status") != "success":
        await message.reply("❌ IP bo‘yicha ma'lumot topilmadi.")
        return

    text = (
        f"IP: {data.get('query', 'N/A')}\n"
        f"Country: {data.get('country', 'N/A')}\n"
        f"ISP: {data.get('isp', 'N/A')}\n"
        #f"ASN: {data.get('as', 'N/A')}"
    )
    await message.reply(text)

# Botni ishga tushirish
if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
