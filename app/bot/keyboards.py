from telegram import ReplyKeyboardMarkup, KeyboardButton

def main_menu():
    kb = [
        [KeyboardButton("📝 Создать заявку")],
        [KeyboardButton("ℹ️ Что умеем"), KeyboardButton("📞 Контакты")],
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def nav_menu():
    kb = [
        [KeyboardButton("⬅️ Назад"), KeyboardButton("⛔️ Отмена")],
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def confirm_menu():
    kb = [
        [KeyboardButton("✅ Подтвердить")],
        [KeyboardButton("⬅️ Назад"), KeyboardButton("⛔️ Отмена")],
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def service_menu():
    kb = [
        [KeyboardButton("🌐 Сайт / лендинг")],
        [KeyboardButton("🤖 Telegram-бот / мини-воронка")],
        [KeyboardButton("⚙️ Автоматизация процессов")],
        [KeyboardButton("🎓 Платформа курса в Telegram")],
        [KeyboardButton("📱 Мобильное приложение")],
        [KeyboardButton("🧩 Консультация")],
        [KeyboardButton("❓ Другое")],
        [KeyboardButton("⛔️ Отмена")],
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)