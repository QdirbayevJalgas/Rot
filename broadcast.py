import logging
from aiogram import types
from aiogram.dispatcher.filters import Command
from loader import dp, db, bot
from data.config import ADMINS
from io import BytesIO
from openpyxl import Workbook

from utils import get_group_link

@dp.message_handler(Command("broadcast"))
async def broadcast_command(message: types.Message):
    from_user_id = str(message.from_user.id)

    # Admin tekshiruvi
    if str(from_user_id) not in ADMINS:
        if not db.is_admin(user_id=from_user_id):
            await message.reply("Siz admin emessiz!")
            return


    if not message.reply_to_message:
        await message.reply("Tarqatılıwı kerek bolǵan xabarǵa juwap retinde jazıń.")
        return

    total_successful = 0
    total_failed = 0

    # --- Groups ga yuborish ---
    groups = db.get_all_groups()
    if not groups:
        await message.reply("Ele hesh qanday gruppa dizimge alınbaǵan.")
        return

    successful = 0
    failed = 0
    results = []  # Statistikanı jiynaw

    status_message = await message.reply("Tarqatıw baslandı...")

    for group_id, title, link in groups:
        try:
            link = await get_group_link(group_id, bot)
            await message.reply_to_message.forward(chat_id=group_id)
            status = "Jiberildi"
            successful += 1
        except Exception as e:
            logging.error(f"Failed to send to group {title} ({group_id}): {e}")
            status = "Jiberilmedi"
            failed += 1
            results.append({
                "Gruppa atı": title,
                "ID": group_id,
                "Silteme": link or "—",
            })

        # Hár 5 dana xabar jiberilgennen soń xabardı jańalaw
        if (successful + failed) % 5 == 0:
            await status_message.edit_text(
                f"Tarqatıldı:\n"
                f"✅ Tabıslı jiberildi: {successful}\n"
                f"❌ Jiberiwde mashqala: {failed}\n"
                f"📝 Jámi gruppalar: {len(groups)}"
            )

    # Excel fayl jaratıw
    wb = Workbook()
    ws = wb.active
    ws.title = "Tarqatılǵan xabar nátiyjesi"

    headers = ["Gruppa atı", "ID", "Silteme"]
    ws.append(headers)

    for row in results:
        ws.append([row[h] for h in headers])

    # Fayldı yadqa saqlaw
    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    # Fayldı jiberiw
    await bot.send_document(
        chat_id=message.chat.id,
        document=types.InputFile(file_stream, filename="broadcast_results.xlsx"),
        caption="Tarqatılǵan xabar jaǵdayı haqqında tolıq maǵlıwmat"
    )

    # Juwmaq
    await status_message.edit_text(
        f"Tarqatıw juwmaqlandı:\n"
        f"✅ Tabıslı jiberildi: {successful}\n"
        f"❌ Jiberiwde mashqala: {failed}\n"
        f"📝 Jámi gruppalar: {len(groups)}"
    )
