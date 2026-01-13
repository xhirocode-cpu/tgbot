from aiogram import Router, types
from aiogram.types import Message, CallbackQuery
from keyboards import manager_topic_kbd
import models

router = Router()

@router.message()
async def handle_group_message(message: Message):
    # Handle messages in the managers group. If message is in a topic, find ticket by thread id and forward to user.
    if message.chat.type not in ("supergroup", "group"):
        return
    # Only process messages that are in a topic
    thread_id = getattr(message, "message_thread_id", None)
    if not thread_id:
        return
    # find ticket by thread id
    # DB: tickets.manager_group_thread_id == thread_id
    row = await models.fetchone("SELECT id, user_id FROM tickets WHERE manager_group_thread_id=%s", (thread_id,))
    if not row:
        return
    ticket_id, user_id = row[0], row[1]
    # Save manager message
    from_user = message.from_user
    await models.add_message(ticket_id, "manager", from_user.id, message.text or "")
    # If ticket not assigned -> assign the first responder
    t = await models.get_active_ticket_for_user(user_id)
    # set first response time
    await models.set_first_response(ticket_id)
    # forward manager message to user
    await router.bot.send_message(chat_id=user_id, text=f"Ответ менеджера:\n{message.text or ''}")
    # Optionally, if not assigned, assign
    # we can auto-assign if assigned_manager_id is null
    ticket_info = await models.fetchone("SELECT assigned_manager_id FROM tickets WHERE id=%s", (ticket_id,))
    if ticket_info and not ticket_info[0]:
        await models.assign_ticket(ticket_id, from_user.id)
        # update service message in topic: you may update pinned message or send a system message
        await router.bot.send_message(chat_id=message.chat.id, text=f"Менеджер @{from_user.username} взял в работу тикет #{ticket_id}", message_thread_id=thread_id)

@router.callback_query(lambda c: c.data and c.data.startswith("mgr_"))
async def handle_mgr_callbacks(query: CallbackQuery):
    data = query.data
    thread_id = query.message.message_thread_id
    # find ticket
    row = await models.fetchone("SELECT id,user_id,assigned_manager_id FROM tickets WHERE manager_group_thread_id=%s", (thread_id,))
    if not row:
        await query.answer("Тикет не найден")
        return
    ticket_id, user_id, assigned = row[0], row[1], row[2]
    if data == "mgr_take":
        await models.assign_ticket(ticket_id, query.from_user.id)
        await query.message.reply(f"Тикет #{ticket_id} назначен менеджеру @{query.from_user.username}", message_thread_id=thread_id)
        await query.answer("Вы взяли тикет")
    elif data == "mgr_resolved":
        await models.resolve_ticket(ticket_id)
        # send rating request to user
        from keyboards import rating_request_kbd
        await router.bot.send_message(chat_id=user_id, text="Если ваш вопрос решён, оцените, пожалуйста, работу менеджера службы поддержки.", reply_markup=rating_request_kbd())
        await query.answer("Тикет помечен как решённый. Запрос на оценку отправлен пользователю.")
    elif data == "mgr_transfer":
        await query.answer("Передача: отправьте /transfer <@username> — TODO")
    else:
        await query.answer()