from aiogram import types

from loader import dp, db, bot


# Echo bot
@dp.message_handler(state=None, chat_type=[types.ChatType.GROUP, types.ChatType.SUPERGROUP])
async def bot_echo(message: types.Message):
    if not db.check_group(chat_id=message.chat.id):
        try:
            # Get current member count
            member_count = await bot.get_chat_members_count(message.chat.id)
        except Exception as e:
            member_count = 0
        db.add_group(message.chat.id, message.chat.title, member_count)