from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def manager_topic_kbd():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧑‍💼 Взять в работу", callback_data="mgr_take")],
        [InlineKeyboardButton(text="🔁 Передать", callback_data="mgr_transfer")],
        [InlineKeyboardButton(text="✅ Вопрос решён", callback_data="mgr_resolved")],
    ])
    return kb

def rating_request_kbd():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton("✅ Оценить менеджера", callback_data="rate_start"),
         InlineKeyboardButton("🔄 Вопрос ещё не решён", callback_data="reopen_by_user")],
    ])
    return kb

def rating_choices_kbd():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton("5 ⭐⭐⭐⭐⭐", callback_data="rate_5"),
            InlineKeyboardButton("4 ⭐⭐⭐⭐", callback_data="rate_4"),
            InlineKeyboardButton("3 ⭐⭐⭐", callback_data="rate_3"),
        ],
        [
            InlineKeyboardButton("2 ⭐⭐", callback_data="rate_2"),
            InlineKeyboardButton("1 ⭐", callback_data="rate_1"),
        ],
        [InlineKeyboardButton("⏭ Не сейчас", callback_data="rate_skip")],
    ])
    return kb