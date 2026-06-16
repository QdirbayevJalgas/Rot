import logging

async def get_group_link(chat_id, bot):
    try:
        chat = await bot.get_chat(chat_id)
        if chat.username:
            return f"https://t.me/{chat.username}"
        else:
            invite_link = await bot.create_chat_invite_link(chat_id)
            return invite_link.invite_link
    except Exception as e:
        logging.error(f"Link olishda xatolik: {e}")
        return "Silteme alıwdıń ilaji joq"
