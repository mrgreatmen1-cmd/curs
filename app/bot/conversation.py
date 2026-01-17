from __future__ import annotations

import random
import string
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from telegram import Update
from telegram.ext import (
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from . import texts
from .keyboards import main_menu, nav_menu, confirm_menu, service_menu

STATE_SERVICE = 10
STATE_GOAL = 20
STATE_CONTEXT = 30
STATE_CONSTRAINTS = 40
STATE_DEADLINE = 50
STATE_RESULT = 60
STATE_CONTACT = 70
STATE_AI_Q = 80
STATE_CONFIRM = 90

BACK = "⬅️ Назад"
CANCEL = "⛔️ Отмена"

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def _gen_request_number() -> str:
    # AIS-20260116-AB12
    date_part = datetime.now().strftime("%Y%m%d")
    tail = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"AIS-{date_part}-{tail}"

def _username(update: Update) -> str:
    u = update.effective_user
    if not u:
        return "unknown"
    return u.username or (u.first_name or "user")

def _get_form(context: ContextTypes.DEFAULT_TYPE) -> Dict[str, Any]:
    return context.user_data.setdefault("form", {})

def _push_history(context: ContextTypes.DEFAULT_TYPE, state: int) -> None:
    hist = context.user_data.setdefault("history", [])
    hist.append(state)

async def _prompt_state(update: Update, context: ContextTypes.DEFAULT_TYPE, state: int) -> int:
    # Пере-спрос для состояния (нужно для кнопки "Назад")
    if state == STATE_SERVICE:
        await update.effective_message.reply_text(texts.ASK_SERVICE, reply_markup=service_menu())
        return STATE_SERVICE
    if state == STATE_GOAL:
        await update.effective_message.reply_text(texts.ASK_GOAL, reply_markup=nav_menu())
        return STATE_GOAL
    if state == STATE_CONTEXT:
        await update.effective_message.reply_text(texts.ASK_CONTEXT, reply_markup=nav_menu())
        return STATE_CONTEXT
    if state == STATE_CONSTRAINTS:
        await update.effective_message.reply_text(texts.ASK_CONSTRAINTS, reply_markup=nav_menu())
        return STATE_CONSTRAINTS
    if state == STATE_DEADLINE:
        await update.effective_message.reply_text(texts.ASK_DEADLINE, reply_markup=nav_menu())
        return STATE_DEADLINE
    if state == STATE_RESULT:
        await update.effective_message.reply_text(texts.ASK_RESULT, reply_markup=nav_menu())
        return STATE_RESULT
    if state == STATE_CONTACT:
        await update.effective_message.reply_text(texts.ASK_CONTACT, reply_markup=nav_menu())
        return STATE_CONTACT
    # fallback
    await update.effective_message.reply_text(texts.ASK_SERVICE, reply_markup=service_menu())
    return STATE_SERVICE

async def go_back(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    hist = context.user_data.get("history", [])
    if not hist:
        return await _prompt_state(update, context, STATE_SERVICE)
    prev = hist.pop()  # возвращаемся на предыдущий шаг
    context.user_data["history"] = hist
    return await _prompt_state(update, context, prev)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text(texts.CANCELLED, reply_markup=main_menu())
    return ConversationHandler.END

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text(texts.WELCOME, reply_markup=main_menu())
    return ConversationHandler.END

async def menu_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    txt = (update.effective_message.text or "").strip()
    if txt == "📝 Создать заявку":
        context.user_data.clear()
        form = _get_form(context)
        form["started_at"] = _now_iso()
        form["telegram_username"] = _username(update)
        await update.effective_message.reply_text(texts.ASK_SERVICE, reply_markup=service_menu())
        return STATE_SERVICE
    if txt == "ℹ️ Что умеем":
        await update.effective_message.reply_text(texts.ABOUT, reply_markup=main_menu())
        return ConversationHandler.END
    if txt == "📞 Контакты":
        await update.effective_message.reply_text(texts.CONTACTS, reply_markup=main_menu())
        return ConversationHandler.END

    await update.effective_message.reply_text("Выберите действие кнопкой ниже 👇", reply_markup=main_menu())
    return ConversationHandler.END

def _mark_activity(context: ContextTypes.DEFAULT_TYPE) -> None:
    bm = context.application.bot_data.get("bot_manager")
    if bm:
        bm["last_update_at"] = _now_iso()

async def service_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["service_type"] = txt
    _push_history(context, STATE_SERVICE)
    await update.effective_message.reply_text(texts.ASK_GOAL, reply_markup=nav_menu())
    return STATE_GOAL

async def goal_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["goal"] = txt
    _push_history(context, STATE_GOAL)
    await update.effective_message.reply_text(texts.ASK_CONTEXT, reply_markup=nav_menu())
    return STATE_CONTEXT

async def context_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["context"] = txt
    _push_history(context, STATE_CONTEXT)
    await update.effective_message.reply_text(texts.ASK_CONSTRAINTS, reply_markup=nav_menu())
    return STATE_CONSTRAINTS

async def constraints_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["constraints"] = txt
    _push_history(context, STATE_CONSTRAINTS)
    await update.effective_message.reply_text(texts.ASK_DEADLINE, reply_markup=nav_menu())
    return STATE_DEADLINE

async def deadline_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["deadline"] = txt
    _push_history(context, STATE_DEADLINE)
    await update.effective_message.reply_text(texts.ASK_RESULT, reply_markup=nav_menu())
    return STATE_RESULT

async def result_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["success_criteria"] = txt
    _push_history(context, STATE_RESULT)
    await update.effective_message.reply_text(texts.ASK_CONTACT, reply_markup=nav_menu())
    return STATE_CONTACT

async def contact_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    form = _get_form(context)
    form["contact"] = txt
    _push_history(context, STATE_CONTACT)

    settings = context.application.bot_data["settings"]
    openai_helper = context.application.bot_data.get("openai_helper")

    # Если OpenAI выключен — сразу к подтверждению
    if (not settings.openai_enabled) or (openai_helper is None):
        return await _to_confirm(update, context)

    await update.effective_message.reply_text(texts.AI_THINKING, reply_markup=nav_menu())
    qs = openai_helper.generate_clarifying_questions(form)
    qs = qs[:4]

    if not qs:
        return await _to_confirm(update, context)

    context.user_data["ai_questions"] = qs
    context.user_data["ai_answers"] = {}
    context.user_data["ai_index"] = 0

    await update.effective_message.reply_text(f"Уточнение 1/{len(qs)}:\n{qs[0]}", reply_markup=nav_menu())
    return STATE_AI_Q

async def aiq_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    qs = context.user_data.get("ai_questions", [])
    idx = int(context.user_data.get("ai_index", 0))
    ans = context.user_data.setdefault("ai_answers", {})

    if idx < len(qs):
        ans[qs[idx]] = txt

    idx += 1
    context.user_data["ai_index"] = idx

    if idx < len(qs):
        await update.effective_message.reply_text(f"Уточнение {idx+1}/{len(qs)}:\n{qs[idx]}", reply_markup=nav_menu())
        return STATE_AI_Q

    return await _to_confirm(update, context)

async def _to_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    form = _get_form(context)
    # Добавим AI-ответы, если есть
    ai_answers = context.user_data.get("ai_answers")
    if ai_answers:
        form["ai_clarifications"] = ai_answers

    settings = context.application.bot_data["settings"]
    openai_helper = context.application.bot_data.get("openai_helper")

    summary = ""
    if settings.openai_enabled and openai_helper is not None:
        summary = openai_helper.generate_summary(form)

    if not summary:
        # Фоллбек резюме без OpenAI
        summary = (
            f"Формат: {form.get('service_type','')}\n"
            f"Цель: {form.get('goal','')}\n"
            f"Контекст: {form.get('context','')}\n"
            f"Ограничения/интеграции: {form.get('constraints','')}\n"
            f"Сроки: {form.get('deadline','')}\n"
            f"Критерий успеха: {form.get('success_criteria','')}\n"
            f"Контакт: {form.get('contact','')}\n"
        )

    form["summary"] = summary

    await update.effective_message.reply_text(
        f"{texts.SUMMARY_TITLE}\n\n{summary}",
        reply_markup=confirm_menu(),
        disable_web_page_preview=True,
    )
    return STATE_CONFIRM

async def confirm_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    _mark_activity(context)
    txt = (update.effective_message.text or "").strip()
    if txt == BACK:
        return await go_back(update, context)
    if txt == CANCEL:
        return await cancel(update, context)

    if txt != "✅ Подтвердить":
        await update.effective_message.reply_text("Нажмите «✅ Подтвердить» или «⬅️ Назад».", reply_markup=confirm_menu())
        return STATE_CONFIRM

    settings = context.application.bot_data["settings"]
    repo = context.application.bot_data.get("repo")

    form = _get_form(context)
    request_number = _gen_request_number()

    telegram_username = form.get("telegram_username", _username(update))

    # Сохраняем в Supabase (если включено)
    saved = False
    if settings.supabase_enabled and repo is not None:
        try:
            repo.save_request(telegram_username=telegram_username, request_number=request_number, payload=form)
            saved = True
        except Exception:
            saved = False

    if saved:
        await update.effective_message.reply_text(texts.SAVED_OK + request_number, reply_markup=main_menu())
    else:
        await update.effective_message.reply_text(texts.SAVE_FAIL + request_number, reply_markup=main_menu())

    context.user_data.clear()
    return ConversationHandler.END

def build_conversation() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CommandHandler("start", start_cmd),
            MessageHandler(filters.Regex(r"^📝 Создать заявку$"), menu_router),
        ],
        states={
            STATE_SERVICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, service_step)],
            STATE_GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, goal_step)],
            STATE_CONTEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, context_step)],
            STATE_CONSTRAINTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, constraints_step)],
            STATE_DEADLINE: [MessageHandler(filters.TEXT & ~filters.COMMAND, deadline_step)],
            STATE_RESULT: [MessageHandler(filters.TEXT & ~filters.COMMAND, result_step)],
            STATE_CONTACT: [MessageHandler(filters.TEXT & ~filters.COMMAND, contact_step)],
            STATE_AI_Q: [MessageHandler(filters.TEXT & ~filters.COMMAND, aiq_step)],
            STATE_CONFIRM: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_step)],
        },
        fallbacks=[
            MessageHandler(filters.Regex(r"^⛔️ Отмена$"), cancel),
            CommandHandler("start", start_cmd),
        ],
        allow_reentry=True,
    )

def build_menu_handler():
    return MessageHandler(filters.TEXT & ~filters.COMMAND, menu_router)