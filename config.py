import os
BOT_TOKEN=os.getenv("BOT_TOKEN","").strip()
API_ID=os.getenv("API_ID","").strip()
API_HASH=os.getenv("API_HASH","").strip()
TELEGRAM_SESSION=os.getenv("TELEGRAM_SESSION","").strip()
ADMIN_IDS={int(v) for v in os.getenv("ADMIN_IDS","").split(",") if v.strip().isdigit()}
RESULT_LIMIT=max(3,min(int(os.getenv("RESULT_LIMIT","8")),12))
if not BOT_TOKEN:
    raise RuntimeError("Set BOT_TOKEN in Render Environment.")
