from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from telegram.ext import Application

from .config import get_settings
from .db import SupabaseRepo
from .openai_client import OpenAIHelper
from .bot.conversation import build_conversation, build_menu_handler

def create_telegram_app(settings) -> Application:
    tg_app = Application.builder().token(settings.telegram_bot_token).build()

    # shared objects via bot_data
    tg_app.bot_data["settings"] = settings
    tg_app.bot_data["bot_manager"] = {"started": False, "last_update_at": None}

    # optional: supabase
    if settings.supabase_enabled:
        tg_app.bot_data["repo"] = SupabaseRepo(settings.supabase_url, settings.supabase_service_key, settings.supabase_table)
    else:
        tg_app.bot_data["repo"] = None

    # optional: openai
    if settings.openai_enabled:
        tg_app.bot_data["openai_helper"] = OpenAIHelper(settings.openai_api_key, settings.openai_model)
    else:
        tg_app.bot_data["openai_helper"] = None

    tg_app.add_handler(build_conversation())
    tg_app.add_handler(build_menu_handler())
    return tg_app

@asynccontextmanager
async def lifespan(api: FastAPI):
    settings = get_settings()
    tg_app = create_telegram_app(settings)

    api.state.settings = settings
    api.state.tg_app = tg_app

    # стартуем бота (long polling) параллельно с FastAPI
    await tg_app.initialize()
    await tg_app.start()
    await tg_app.updater.start_polling(drop_pending_updates=True)

    tg_app.bot_data["bot_manager"]["started"] = True

    yield

    # останавливаем корректно
    try:
        await tg_app.updater.stop()
    except Exception:
        pass
    try:
        await tg_app.stop()
    except Exception:
        pass
    try:
        await tg_app.shutdown()
    except Exception:
        pass

api = FastAPI(lifespan=lifespan)

@api.get("/")
async def root():
    return {"status": "ok", "service": "telegram-bot-web-service"}

@api.get("/healthz")
async def healthz():
    # Render health checks работают для web services :contentReference[oaicite:5]{index=5}
    tg_app = api.state.tg_app
    bm = tg_app.bot_data.get("bot_manager", {})
    return {
        "status": "ok",
        "bot_started": bool(bm.get("started")),
        "last_update_at": bm.get("last_update_at"),
    }