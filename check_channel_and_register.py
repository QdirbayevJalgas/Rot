from aiogram import types
from loader import dp, db, bot
import logging

@dp.message_handler(chat_type=types.ChatType.CHANNEL)
async def register_channel(message: types.Message):
    chat_id = message.chat.id
    title = message.chat.title

    try:
        # Get member count
        member_count = await bot.get_chat_members_count(chat_id)
        
        # Add or update channel in database
        db.add_channel(chat_id, title, member_count)
        logging.info(f"Channel registered/updated: {title} (ID: {chat_id}), Members: {member_count}")
        
    except Exception as e:
        logging.error(f"Error registering channel {title} (ID: {chat_id}): {e}")
        # Still try to add channel with 0 members if we can't get the count
        db.add_channel(chat_id, title, 0)

@dp.channel_post_handler()
async def handle_channel_post(message: types.Message):
    """Handle new posts in channels where the bot is an admin"""
    chat_id = message.chat.id
    title = message.chat.title

    try:
        # Get member count
        member_count = await bot.get_chat_members_count(chat_id)
        
        # Add or update channel in database
        db.add_channel(chat_id, title, member_count)
        logging.info(f"Channel registered/updated from post: {title} (ID: {chat_id}), Members: {member_count}")
        
    except Exception as e:
        logging.error(f"Error registering channel from post {title} (ID: {chat_id}): {e}")
        # Still try to add channel with 0 members if we can't get the count
        db.add_channel(chat_id, title, 0)