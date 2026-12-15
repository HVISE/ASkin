import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_KEY = os.getenv("OPENAI_API_KEY")
    BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    MODEL = os.getenv("MODEL", "gpt-4o-mini")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))
    HISTORY_LIMIT = 10
    NOTIFIER = os.getenv("NOTIFIER", "console")

settings = Settings()