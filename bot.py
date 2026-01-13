import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
import config
import db
import models
from handlers_user import router as user_router
from handlers_manager import router as mgr_router
from handlers_admin import router as admin_router
from keyboards import manager_topic_kbd
from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder

async def main():
    bot = Bot(token=config.BOT_TOKEN, parse_mode="HTML")
    dp = Dispatcher()
    # attach config for handlers that need it
    bot.config = config

    # init db
    await db.init_db_pool()

    # include routers
    dp.include_router(user_router)
    dp.include_router(mgr_router)
    dp.include_router(admin_router)

    # global handler: when a new ticket is created we want to create a forum topic in manager group
    # For simplicity, we detect a new ticket by monitoring messages sent by bot to manager group that start with "Новый тикет #"
    @dp.message()
    async def on_any_message(message: Message):
        # if bot sent a message to manager group indicating new ticket, create a forum topic
        if message.chat.id == config.MANAGER_GROUP_ID and message.from_user and message.from_user.is_bot:
            text = message.text or ""
            if text.startswith("Новый тикет #"):
                # parse ticket id
                try:
                    rest = text.split()[2]
                    ticket_id = int(rest.strip().lstrip("#"))
                except Exception:
                    return
                # create forum topic
                title = f"#{ticket_id} | {ticket_id}"
                try:
                    res = await bot.create_forum_topic(chat_id=config.MANAGER_GROUP_ID, name=title)
                    thread_id = res.message_thread_id
                    # send pinned service message with buttons
                    msg = await bot.send_message(chat_id=config.MANAGER_GROUP_ID, text=f"Тикет #{ticket_id} — статус NEW", message_thread_id=thread_id, reply_markup=manager_topic_kbd())
                    # pin service message in topic (bots can pin)
                    try:
                        await bot.pin_chat_message(chat_id=config.MANAGER_GROUP_ID, message_id=msg.message_id, disable_notification=True)
                    except Exception:
                        pass
                    # store in DB
                    await models.set_ticket_thread(ticket_id, thread_id, msg.message_id)
                except Exception as e:
                    print("Ошибка создания темы:", e)

    print("Bot started")
    try:
        await dp.start_polling(bot)
    finally:
        await db.close_db_pool()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())