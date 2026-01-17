import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "AI Systems Intake Bot")

    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")

    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_service_key: str = os.getenv("SUPABASE_SERVICE_KEY", "")
    supabase_table: str = os.getenv("SUPABASE_TABLE", "requests")

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    @property
    def supabase_enabled(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_key and self.supabase_table)

    @property
    def openai_enabled(self) -> bool:
        return bool(self.openai_api_key and self.openai_model)

def get_settings() -> Settings:
    s = Settings()
    if not s.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не задан в .env")
    return s