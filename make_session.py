"""
Run this locally/on a trusted computer, not as a Render service.
It interactively logs into your own Telegram account and prints a StringSession.
Never publish or send the session string to anyone.
"""
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession
from config import API_ID, API_HASH

async def main():
    if not API_ID or not API_HASH:
        raise RuntimeError("Set API_ID and API_HASH in environment first.")
    async with TelegramClient(StringSession(),int(API_ID),API_HASH) as client:
        print("\\nTELEGRAM_SESSION (secret; copy directly to Render Environment):\\n")
        print(client.session.save())
        print("\\nDo not commit this value to GitHub. Anyone with it may access your Telegram account.")

if __name__=="__main__":
    asyncio.run(main())
