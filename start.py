from aiogram import types
from aiogram.dispatcher.filters.builtin import CommandStart
from loader import dp, db, bot
from data.config import ADMINS
import logging

# Admin buyruqlari ro'yxati
ADMIN_COMMANDS = [
    types.BotCommand("start", "Gruppanı dizimge alıw"),
    types.BotCommand("export", "Maǵlıwmatlardı Excel faylǵa eksport etiw"),
    types.BotCommand("broadcast", "Xabar tarqatıw"),
    types.BotCommand("addadmin", "Jańa admin qosıw"),
    types.BotCommand("deladmin", "Admin óshiriw"),
    types.BotCommand("admins", "Adminler dizimi"),
]

# Oddiy foydalanuvchi buyruqlari
USER_COMMANDS = [
    types.BotCommand("start", "Botni ishga tushirish"),
]

async def set_user_commands(user_id: int):
    """Foydalanuvchiga faqat /start ko'rsatish"""
    await bot.set_my_commands(
        USER_COMMANDS,
        scope=types.BotCommandScopeChat(chat_id=user_id)
    )

async def set_admin_commands(user_id: int):
    """Adminga barcha buyruqlarni ko'rsatish"""
    await bot.set_my_commands(
        ADMIN_COMMANDS,
        scope=types.BotCommandScopeChat(chat_id=user_id)
    )

@dp.message_handler(CommandStart())
async def bot_start(message: types.Message):
    try:
        if message.chat.type in [types.ChatType.GROUP, types.ChatType.SUPERGROUP]:
            if str(message.from_user.id) in ADMINS:
                chat_id = message.chat.id
                chat_title = message.chat.title
                
                try:
                    member_count = await bot.get_chat_members_count(chat_id)
                except Exception as e:
                    logging.error(f"Error getting member count: {e}")
                    member_count = 0

                try:
                    db.add_group(chat_id, chat_title, member_count)
                    await message.answer("Gruppa dizimge alındı!\n\n")
                    logging.info(f"Group registered by admin: {chat_title} (ID: {chat_id}, Members: {member_count})")
                except Exception as e:
                    logging.error(f"Error registering group: {e}")
                    await message.answer("Qátelik júzege keldi. Ótinish keynenlew qaytadan háreket etip kóriń.")
            else:
                return

        elif message.chat.type == types.ChatType.PRIVATE:
            user_id = message.from_user.id
            full_name = message.from_user.full_name
            username = message.from_user.username

            try:
                db.add_user(user_id=user_id, full_name=full_name, username=username)
                logging.info(f"User registered: {full_name} (ID: {user_id})")

                if str(user_id) in ADMINS or db.is_admin(user_id):
                    # Admin menyusini o'rnatish
                    await set_admin_commands(user_id)

                    await message.answer(
                        f"👋 Sálem, {full_name}!\n\n"
                        f"Administratorlar ushın buyrıqlar:\n"
                        f"/start - Gruppanı dizimge alıw (gruppada isleydi)\n"
                        f"/export - Maǵlıwmatlardı Excel faylǵa eksport etiw\n"
                        f"/broadcast - Xabar tarqatıw\n"
                        f"/addadmin - Jańa admin qosıw\n"
                        f"/deladmin - Admin óshiriw\n"
                        f"/admins - Adminler dizimi"
                    )
                else:
                    # Oddiy user menyusini o'rnatish — faqat /start
                    await set_user_commands(user_id)

                    await message.answer(f"👋 Sálem, {full_name}!")

            except Exception as e:
                logging.error(f"Error registering user: {e}")
                await message.answer("❌ Qátelik júzege keldi. Keynenlew háreket etip kóriń.")

    except Exception as e:
        logging.error(f"Error in start command: {e}")
        await message.answer("❌ Qátelik júzege keldi. Keynenlew háreket etip kóriń.")