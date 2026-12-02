import asyncio, logging, html
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from config import BOT_TOKEN, ADMIN_IDS, RESULT_LIMIT
from telegram_search import TelegramFinder
from keepalive import start_keepalive

logging.basicConfig(level=logging.INFO)
bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
finder = TelegramFinder()

CATS = {
    "🔎 Buscar en Telegram": "all",
    "📢 Canales y mensajes": "messages",
    "📁 Archivos": "files",
    "🎬 Vídeos": "videos",
    "🎵 Música": "music",
    "🖼 Imágenes": "images",
}
waiting = {}

def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔎 Buscar en Telegram", callback_data="cat:all"),
         InlineKeyboardButton(text="📢 Canales/mensajes", callback_data="cat:messages")],
        [InlineKeyboardButton(text="📁 Archivos", callback_data="cat:files"),
         InlineKeyboardButton(text="🎬 Vídeos", callback_data="cat:videos")],
        [InlineKeyboardButton(text="🎵 Música", callback_data="cat:music"),
         InlineKeyboardButton(text="🖼 Imágenes", callback_data="cat:images")],
    ])

@dp.message(CommandStart())
async def start(m: Message):
    waiting.pop(m.from_user.id, None)
    await m.answer(
        "🔎 <b>FFBUSCADOR · Telegram Search</b>\n\n"
        "Este bot busca en Telegram mediante una sesión MTProto autorizada.\n"
        "Pulsa una categoría y luego envía tu consulta.\n\n"
        "<i>La búsqueda está limitada a lo que Telegram permite a esa cuenta; "
        "no accede a chats privados de otras personas.</i>",
        reply_markup=menu())

@dp.message(Command("help"))
async def help_cmd(m: Message):
    await m.answer(
        "<b>Uso</b>\n/search texto — búsqueda en Telegram\n"
        "/channels texto — canales y mensajes\n/files texto — documentos/archivos\n"
        "/videos texto — vídeos\n/images texto — imágenes\n/music texto — audio/música\n"
        "/status — comprobar conexión\n/cancel — cancelar selección\n\n"
        "También pulsa una categoría del menú.")

@dp.message(Command("cancel"))
async def cancel(m: Message):
    waiting.pop(m.from_user.id, None)
    await m.answer("Búsqueda cancelada.", reply_markup=menu())

@dp.message(Command("status"))
async def status(m: Message):
    try:
        info = await finder.status()
        await m.answer("🟢 Motor Telegram conectado\nCuenta: " + html.escape(info))
    except Exception as e:
        logging.exception("status")
        await m.answer("🔴 Motor no conectado. Revisa TELEGRAM_SESSION en Render.")

async def search_and_send(m: Message, query: str, category="all"):
    query=query.strip()
    if not query:
        waiting[m.from_user.id]=category
        await m.answer("Escribe ahora la consulta que quieres buscar dentro de Telegram.\n/cancel para cancelar.")
        return
    msg=await m.answer("🔍 Buscando dentro de Telegram…")
    try:
        results=await finder.search(query, category, RESULT_LIMIT)
        if not results:
            await msg.edit_text("No aparecieron resultados para esa consulta. Prueba otra palabra o categoría.")
            return
        chunks=[]
        buttons=[]
        for i,r in enumerate(results,1):
            title=html.escape((r.get("title") or "Mensaje de Telegram")[:180])
            desc=html.escape((r.get("text") or "")[:300])
            link=r.get("link")
            chunks.append(f"<b>{i}. {title}</b>\n{desc or '<i>Sin texto de vista previa</i>'}")
            if link and link.startswith("https://t.me/"):
                buttons.append([InlineKeyboardButton(text=f"📨 Abrir resultado {i}",url=link)])
        output=f"🔎 <b>Telegram · {html.escape(query)}</b>\n\n"+"\n\n".join(chunks)
        if buttons:
            buttons.append([InlineKeyboardButton(text="🔁 Nueva búsqueda",callback_data="again")])
        await msg.edit_text(output[:3900],reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None,
                            disable_web_page_preview=True)
    except Exception:
        logging.exception("telegram search")
        await msg.edit_text("⚠️ No se pudo realizar la búsqueda. Comprueba la sesión MTProto y vuelve a intentar.")

@dp.callback_query(lambda c: c.data and c.data.startswith("cat:"))
async def category_cb(c):
    category=c.data.split(":",1)[1]
    waiting[c.from_user.id]=category
    labels={"all":"Telegram","messages":"canales y mensajes","files":"archivos","videos":"vídeos","music":"música","images":"imágenes"}
    await c.message.answer(f"Escribe la consulta para buscar en {labels.get(category,'Telegram')}.")
    await c.answer()

@dp.callback_query(lambda c: c.data=="again")
async def again(c):
    await c.message.answer("Selecciona una categoría y envía la consulta.",reply_markup=menu())
    await c.answer()

@dp.message(Command("search"))
async def cmd_search(m): await search_and_send(m,m.text.partition(" ")[2],"all")
@dp.message(Command("channels"))
async def cmd_channels(m): await search_and_send(m,m.text.partition(" ")[2],"messages")
@dp.message(Command("files"))
async def cmd_files(m): await search_and_send(m,m.text.partition(" ")[2],"files")
@dp.message(Command("videos"))
async def cmd_videos(m): await search_and_send(m,m.text.partition(" ")[2],"videos")
@dp.message(Command("images"))
async def cmd_images(m): await search_and_send(m,m.text.partition(" ")[2],"images")
@dp.message(Command("music"))
async def cmd_music(m): await search_and_send(m,m.text.partition(" ")[2],"music")

@dp.message()
async def text_handler(m: Message):
    if not m.text or m.text.startswith("/"): return
    cat=waiting.pop(m.from_user.id,"all")
    await search_and_send(m,m.text,cat)

async def main():
    await finder.start()
    start_keepalive()
    await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(main())
