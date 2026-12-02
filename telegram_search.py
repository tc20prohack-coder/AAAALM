import os, asyncio, logging
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError
from config import API_ID, API_HASH, TELEGRAM_SESSION

class TelegramFinder:
    def __init__(self):
        self.client=None
        self.lock=asyncio.Lock()

    async def start(self):
        if not API_ID or not API_HASH or not TELEGRAM_SESSION:
            logging.warning("MTProto credentials/session missing. Bot interface can start, but Telegram search is disabled.")
            return
        self.client=TelegramClient(StringSession(TELEGRAM_SESSION),API_ID,API_HASH)
        await self.client.connect()
        if not await self.client.is_user_authorized():
            await self.client.disconnect()
            self.client=None
            raise RuntimeError("TELEGRAM_SESSION is invalid or expired; regenerate it using make_session.py")

    async def status(self):
        if not self.client or not await self.client.is_user_authorized():
            raise RuntimeError("MTProto unavailable")
        me=await self.client.get_me()
        return ("@"+me.username) if me.username else str(me.id)

    async def search(self, query, category="all", limit=8):
        if not self.client:
            raise RuntimeError("Missing MTProto session")
        # Telegram global message search is provided by messages.search.
        # Filter media locally after retrieving global matches.
        async with self.lock:
            try:
                messages=await self.client.get_messages(None,search=query,limit=max(limit*4,30))
            except FloodWaitError as e:
                await asyncio.sleep(min(e.seconds,90))
                messages=await self.client.get_messages(None,search=query,limit=max(limit*4,30))
        out=[]
        for msg in messages:
            if not msg: continue
            media=msg.media
            is_photo=bool(msg.photo)
            is_video=bool(msg.video) or bool(getattr(msg,"video_note",False))
            is_audio=bool(msg.audio) or bool(getattr(msg,"voice",False)) or bool(getattr(msg,"music",False))
            is_file=bool(media)
            if category=="images" and not is_photo: continue
            if category=="videos" and not is_video: continue
            if category=="music" and not is_audio: continue
            if category=="files" and not is_file: continue
            chat=await msg.get_chat()
            username=getattr(chat,"username",None)
            if username:
                link=f"https://t.me/{username}/{msg.id}"
                label="@"+username
            else:
                # Private/supergroup link format only works for members with access.
                cid=str(getattr(chat,"id",""))
                raw=cid[4:] if cid.startswith("-100") else cid
                link=f"https://t.me/c/{raw}/{msg.id}" if raw else None
                label=getattr(chat,"title",None) or "Telegram chat"
            text=(msg.message or "").strip()
            media_label=" · archivo adjunto" if media else ""
            out.append({"title":f"{label} · mensaje {msg.id}{media_label}","text":text,"link":link})
            if len(out)>=limit: break
        return out
