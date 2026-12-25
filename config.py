import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "daypilot.db")
TIMEZONE = os.getenv("TIMEZONE", "Asia/Almaty")
