from aiogram import Router, types
from aiogram.filters import Command
import models
from config import ADMIN_IDS

router = Router()

def is_admin(user_id: int):
    return user_id in ADMIN_IDS

@router.message(Command("admin"))
async def admin_panel(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.reply("У вас нет доступа.")
        return
    text = "Админ-панель (команды):\n" \
           "/managers - список менеджеров\n" \
           "/add_manager <id> - добавить менеджера\n" \
           "/remove_manager <id> - удалить менеджера\n" \
           "/rating - рейтинг менеджеров\n"
    await message.reply(text)

@router.message(Command("managers"))
async def cmd_managers(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    rows = await models.list_managers()
    if not rows:
        await message.reply("Список менеджеров пуст.")
        return
    text = "Менеджеры:\n" + "\n".join([f"{r[0]} @{r[1] or ''}" for r in rows])
    await message.reply(text)

@router.message()
async def admin_unknown(message: types.Message):
    # minimal handler pass
    return