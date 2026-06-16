from aiogram import types
from loader import dp
import logging


@dp.message_handler(content_types=types.ContentTypes.DOCUMENT, chat_type=[types.ChatType.GROUP, types.ChatType.SUPERGROUP])
async def delete_apk_files(message: types.Message):
    # Check if the document is an APK file
    if message.document.file_name.lower().endswith('.apk'):
        try:
            # Delete the message containing the APK file
            await message.delete()
            # Send a warning message
            await message.answer("Ótinish, gruppaǵa APK fayl jibermeń!")
            logging.info(f"Deleted APK file: {message.document.file_name} from {message.chat.title}")
        except Exception as e:
            logging.error(f"Error deleting APK file: {e}")