from aiogram import types
from loader import dp, db, bot
import logging

@dp.message_handler(content_types=types.ContentTypes.NEW_CHAT_MEMBERS)
async def new_chat_members(message: types.Message):
    # Update member count
    try:
        chat_member_count = await bot.get_chat_members_count(message.chat.id)
        db.update_group_member_count(message.chat.id, chat_member_count)
    except Exception as e:
        logging.error(f"Error updating member count: {e}")

@dp.message_handler(content_types=types.ContentTypes.LEFT_CHAT_MEMBER)
async def left_chat_member(message: types.Message):
    # Update member count
    try:
        chat_member_count = await bot.get_chat_members_count(message.chat.id)
        db.update_group_member_count(message.chat.id, chat_member_count)
    except Exception as e:
        logging.error(f"Error updating member count: {e}")

# Add a command to check current group registration
@dp.message_handler(commands=['checkgroup'])
async def check_group_registration(message: types.Message):
    if message.chat.type in [types.ChatType.GROUP, types.ChatType.SUPERGROUP]:
        groups = db.get_all_groups()
        is_registered = any(group[0] == message.chat.id for group in groups) if groups else False
        
        if is_registered:
            await message.reply("Bul gruppaǵa xabar tarqatıwǵa boladı ✅")
        else:
            await message.reply("Gruppa dizimge alınbaǵan. Sol sebepli bul gruppaǵa xabar tarqata almaysız ❌") 