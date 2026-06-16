from aiogram import types
from aiogram.dispatcher.filters import Command
from loader import dp, db, bot
from data.config import ADMINS
import logging

async def check_admin(user_id):
    """Check if user is admin either in config or database"""
    return str(user_id) in ADMINS or db.is_admin(user_id)

@dp.message_handler(Command("addadmin"), chat_type=types.ChatType.PRIVATE)
async def add_admin_command(message: types.Message):
    try:
        # Check if command sender is admin
        if not await check_admin(message.from_user.id):
            return

        # Parse command arguments
        args = message.get_args()
        if not args:
            await message.answer("Ótinish ID nomerin jazıń.\n"
                               "Máselen: /addadmin 1234567")
            return

        try:
            new_admin_id = int(args)
        except ValueError:
            await message.answer("ID tek ǵana sanlardan ibarat bolıwı kerek.\n"
                               "Máselen: /addadmin 1234567")
            return

        # Check if user already is admin
        if await check_admin(new_admin_id):
            await message.answer("Kórsetilgen paydalanıwshı álle qashan admin.")
            return

        try:
            # Get user info from Telegram
            user_info = await bot.get_chat(new_admin_id)
            
            # Add admin to database
            db.add_admin(
                user_id=new_admin_id,
                full_name=user_info.full_name,
                username=user_info.username,
                added_by=message.from_user.id
            )

            # Send success message
            response = (f"Jańa admin:\n\n"
                       f"Atı: {user_info.full_name}\n"
                       f"ID: {new_admin_id}\n")
            if user_info.username:
                response += f"📝 Username: @{user_info.username}\n"
            
            await message.answer(response)
            
            # Notify new admin
            try:
                await bot.send_message(
                    new_admin_id,
                    "🎉 Sizge bot ushın administratorlıq huqıqı berildi."
                )
            except Exception as e:
                logging.error(f"Could not notify new admin: {e}")

        except Exception as e:
            await message.answer("❌ Kórsetilgen ID paydalanıwshılar qatarında joq.")
            logging.error(f"Error adding admin: {e}")

    except Exception as e:
        logging.error(f"Error in add_admin_command: {e}")
        await message.answer("Qátelik júzege keldi. Ótinish keynenlew qaytadan háreket etip kóriń	.")

@dp.message_handler(Command("deladmin"), chat_type=types.ChatType.PRIVATE)
async def remove_admin_command(message: types.Message):
    try:
        # Check if command sender is admin
        if not await check_admin(message.from_user.id):
            return

        # Parse command arguments
        args = message.get_args()
        if not args:
            await message.answer("❌ ID paydalanıwshın jazıń.\n"
                               "Máselen: /deladmin 1234567")
            return

        try:
            admin_id = int(args)
        except ValueError:
            await message.answer("❌ ID paydalanıwshı tek ǵana sanlardan ibarat bolıwı kerek.\n"
                               "Máselen: /deladmin 1234567")
            return

        # Check if user is in config ADMINS
        if str(admin_id) in ADMINS:
            await message.answer("❌ Qátelik júzege keldi. Admin qátelikten járdem etiw qaytadan háreket etip kóriń	.")
            return

        # Check if user is admin in database
        if not db.is_admin(admin_id):
            await message.answer("❌ Bul paydalanıwshı admin emes.")
            return

        # Remove admin from database
        db.remove_admin(admin_id)

        await message.answer("✅ Administrator tabıslı óshirildi.")

        # Notify removed admin
        try:
            await bot.send_message(
                admin_id,
                "ℹ️ Administratorlıq huqıqlarıńız biykar etildi."
            )
        except Exception as e:
            logging.error(f"Could not notify removed admin: {e}")

    except Exception as e:
        logging.error(f"Error in remove_admin_command: {e}")
        await message.answer("❌ Qátelik júzege keldi. Admin qátelikten járdem etiw qaytadan háreket etip kóriń	.")

@dp.message_handler(Command("admins"), chat_type=types.ChatType.PRIVATE)
async def list_admins_command(message: types.Message):
    try:
        # Check if command sender is admin
        if not await check_admin(message.from_user.id):
            return

        # Get all admins from database
        db_admins = db.get_all_admins()
        
        response = ["👥 Adminler dizimi:\n"]
        
        # Add config admins
        response.append("\n📋 Bas adminler:")
        for admin_id in ADMINS:
            try:
                user_info = await bot.get_chat(int(admin_id))
                response.append(f"\n👤 {user_info.full_name}")
                response.append(f"🆔 {admin_id}")
                if user_info.username:
                    response.append(f"📝 @{user_info.username}")
            except Exception:
                response.append(f"\n🆔 {admin_id}")

        # Add database admins
        if db_admins:
            response.append("\n\n📋 Qosımsha adminler:")
            for admin_id, full_name, username, added_by, added_date in db_admins:
                if str(admin_id) not in ADMINS:  # Skip if already listed in config admins
                    response.append(f"\n👤 {full_name}")
                    response.append(f"🆔 {admin_id}")
                    if username:
                        response.append(f"📝 @{username}")
                    if added_by:
                        try:
                            added_by_user = await bot.get_chat(added_by)
                            response.append(f"➕ Qostı: {added_by_user.full_name}")
                        except Exception:
                            response.append(f"➕ Qostı: ID {added_by}")
                    response.append(f"📅 Sáne: {added_date}")

        await message.answer("\n".join(response))

    except Exception as e:
        logging.error(f"Error in list_admins_command: {e}")
        await message.answer("Qátelik júzege keldi. Adminler jazımınıń qátelikten járdem etiw qaytadan háreket etip kóriń		.") 