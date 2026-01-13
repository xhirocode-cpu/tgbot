from aiogram import Router, types
from aiogram.filters import Command
from config import AUTO_REPLY_TEXT
import models
from keyboards import rating_choices_kbd, rating_request_kbd
from aiogram import Bot
from aiogram.types import InputTextMessageContent

router = Router()

@router.message()
async def handle_private_message(message: types.Message, bot: Bot):
    print('log')
    
    # handle only private chats
    if message.chat.type != "private":
        return

    user = message.from_user
    # ensure user exists in DB
    await models.ensure_user(user.id, user.username, user.first_name, user.last_name)

    # find active ticket for this user
    ticket = await models.get_active_ticket_for_user(user.id)

    if not ticket:
        # 1️⃣ Create new ticket
        ticket_id = await models.create_ticket(user.id, subject=None)
        # store user's first message
        await models.add_message(ticket_id, "user", user.id, message.text or "")
        
        # 2️⃣ Auto-reply to user
        if AUTO_REPLY_TEXT:
            await message.answer(AUTO_REPLY_TEXT)
        
        # 3️⃣ Notify managers
        # We send a special "system message" to manager group to signal new ticket
        manager_group_id = int(bot.config.MANAGER_GROUP_ID)
        notification_text = f"Новый тикет #{ticket_id} от @{user.username or user.id}\n{message.text or ''}"
        notification_msg = await bot.send_message(
            chat_id=manager_group_id,
            text=notification_text
        )

        # 4️⃣ Optionally, we could pin this message or track it
        # await bot.pin_chat_message(chat_id=manager_group_id, message_id=notification_msg.message_id)

        return

    # Existing active ticket
    ticket_id = ticket[0]
    thread_id = ticket[2]  # message_thread_id in forum topic if exists

    # store message in DB
    await models.add_message(ticket_id, "user", user.id, message.text or "")

    manager_group_id = int(bot.config.MANAGER_GROUP_ID)

    if thread_id:
        # 5️⃣ Forward message to manager group topic
        await bot.send_message(
            chat_id=manager_group_id,
            text=f"Сообщение от @{user.username or user.id}:\n{message.text or ''}",
            message_thread_id=int(thread_id)
        )
    else:
        # 6️⃣ Fallback: no topic yet, just send to manager general chat
        await bot.send_message(
            chat_id=manager_group_id,
            text=f"(Нет темы) Сообщение от @{user.username or user.id}:\n{message.text or ''}"
        )