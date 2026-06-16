from aiogram import types
from aiogram.dispatcher.filters import Command
from loader import dp, db, bot
from data.config import ADMINS
import logging
from datetime import datetime
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

@dp.message_handler(Command("export"))
async def export_data(message: types.Message):
    from_user_id = str(message.from_user.id)
    print(from_user_id, ADMINS, from_user_id in ADMINS)

    if from_user_id not in ADMINS:
        if not db.is_admin(user_id=from_user_id):
            await message.reply("Siz admin emessiz!")
            return

    try:
        # Get all data
        groups = db.get_all_groups()
        users = db.get_all_users()
        db_admins = db.get_all_admins()
        channels = db.get_all_channels()

        # Create directory for exports if it doesn't exist
        os.makedirs('exports', exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f'exports/bot_data_{timestamp}.xlsx'

        # Create a new workbook
        wb = Workbook()
        
        # Create Admins sheet first
        admins_sheet = wb.active
        admins_sheet.title = "Administratorlar"
        
        # Style for headers
        header_font = Font(bold=True)
        header_fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
        
        # Admins sheet headers
        admins_sheet['A1'] = "ID"
        admins_sheet['B1'] = "Tolıq atı"
        admins_sheet['C1'] = "Username"
        admins_sheet['D1'] = "Tip"
        admins_sheet['E1'] = "Qostı"
        
        # Apply styles to headers
        for cell in admins_sheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
        
        # Add admins data
        row = 2
        # First add config admins
        for admin_id in ADMINS:
            try:
                user_info = await bot.get_chat(int(admin_id))
                admins_sheet[f'A{row}'] = admin_id
                admins_sheet[f'B{row}'] = user_info.full_name
                admins_sheet[f'C{row}'] = f"@{user_info.username}" if user_info.username else "Joq"
                admins_sheet[f'D{row}'] = "Tiykarǵı"
                admins_sheet[f'E{row}'] = "Bas admin"
                row += 1
            except Exception as e:
                logging.error(f"Error getting admin info: {e}")
                admins_sheet[f'A{row}'] = admin_id
                admins_sheet[f'B{row}'] = "Maǵlıwmat joq"
                admins_sheet[f'D{row}'] = "Tiykarǵı"
                admins_sheet[f'E{row}'] = "Bas admin"
                row += 1

        # Then add database admins
        if db_admins:
            for admin_id, full_name, username, added_by, added_date in db_admins:
                if str(admin_id) not in ADMINS:  # Skip if already added from config
                    admins_sheet[f'A{row}'] = admin_id
                    admins_sheet[f'B{row}'] = full_name
                    admins_sheet[f'C{row}'] = f"@{username}" if username else "Joq"
                    admins_sheet[f'D{row}'] = "Qosımsha"
                    try:
                        if added_by:
                            added_by_user = await bot.get_chat(added_by)
                            admins_sheet[f'E{row}'] = f"Qostı: {added_by_user.full_name}"
                        else:
                            admins_sheet[f'E{row}'] = "Maǵlıwmat joq"
                    except Exception:
                        admins_sheet[f'E{row}'] = f"Qostı: ID {added_by}"
                    row += 1

        # Adjust column widths for admins
        admins_sheet.column_dimensions['A'].width = 15
        admins_sheet.column_dimensions['B'].width = 30
        admins_sheet.column_dimensions['C'].width = 20
        admins_sheet.column_dimensions['D'].width = 20
        admins_sheet.column_dimensions['E'].width = 35

        # Create Groups sheet
        groups_sheet = wb.create_sheet(title="Gruppalar")
        
        # Groups sheet headers
        groups_sheet['A1'] = "ID Chat"
        groups_sheet['B1'] = "Atı"
        groups_sheet['C1'] = "Paydalanıwshılar sánı"
        
        # Apply styles to headers
        for cell in groups_sheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
        
        # Add groups data
        if groups:
            for row, (chat_id, title, member_count) in enumerate(groups, start=2):
                groups_sheet[f'A{row}'] = chat_id
                groups_sheet[f'B{row}'] = title
                groups_sheet[f'C{row}'] = member_count
                
                # Center the member count
                groups_sheet[f'C{row}'].alignment = Alignment(horizontal='center')
        
        # Adjust column widths for groups
        groups_sheet.column_dimensions['A'].width = 15
        groups_sheet.column_dimensions['B'].width = 40
        groups_sheet.column_dimensions['C'].width = 20

        # Create Users sheet
        users_sheet = wb.create_sheet(title="Paydalanıwshılar")

        # Users sheet headers
        users_sheet['A1'] = "ID paydalanıwshı"
        users_sheet['B1'] = "Tolıq atı"
        users_sheet['C1'] = "Username"
        users_sheet['D1'] = "Qosılǵan waqıtı"

        # Apply styles to headers
        for cell in users_sheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')

        # Add users data
        if users:
            for row, (user_id, full_name, username, joined_date) in enumerate(users, start=2):
                users_sheet[f'A{row}'] = user_id
                users_sheet[f'B{row}'] = full_name
                users_sheet[f'C{row}'] = username or "Joq"
                users_sheet[f'D{row}'] = joined_date

        # Adjust column widths for users
        users_sheet.column_dimensions['A'].width = 15
        users_sheet.column_dimensions['B'].width = 30
        users_sheet.column_dimensions['C'].width = 20
        users_sheet.column_dimensions['D'].width = 25

        # Create Channels sheet
        channels_sheet = wb.create_sheet(title="Kanallar")
        
        # Channels sheet headers
        channels_sheet['A1'] = "ID Chat"
        channels_sheet['B1'] = "Atı"
        channels_sheet['C1'] = "Paydalanıwshılar sánı"
        
        # Apply styles to headers
        for cell in channels_sheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
        
        # Add channels data
        if channels:
            for row, (chat_id, title, member_count) in enumerate(channels, start=2):
                channels_sheet[f'A{row}'] = chat_id
                channels_sheet[f'B{row}'] = title
                channels_sheet[f'C{row}'] = member_count
                
                # Center the member count
                channels_sheet[f'C{row}'].alignment = Alignment(horizontal='center')
        
        # Adjust column widths for channels
        channels_sheet.column_dimensions['A'].width = 15
        channels_sheet.column_dimensions['B'].width = 40
        channels_sheet.column_dimensions['C'].width = 20

        # Create Summary sheet
        summary_sheet = wb.create_sheet(title="Maǵlıwmatnama")
        
        summary_sheet['A1'] = "📊 Jámi statistika"
        summary_sheet['A1'].font = Font(bold=True, size=14)
        
        summary_sheet['A3'] = "Adminler sanı:"
        summary_sheet['B3'] = len(ADMINS) + len([a for a in db_admins if str(a[0]) not in ADMINS])
        
        summary_sheet['A4'] = "Gruppalar sanı:"
        summary_sheet['B4'] = len(groups) if groups else 0
        
        summary_sheet['A5'] = "Paydalanıwshılar sanı:"
        summary_sheet['B5'] = len(users) if users else 0
        
        if groups:
            summary_sheet['A6'] = "Gruppalardaǵı paydalanıwshılar sánı:"
            summary_sheet['B6'] = sum(group[2] for group in groups)
        
        # Update Summary sheet with channel information
        summary_sheet['A7'] = "Kanallar sanı:"
        summary_sheet['B7'] = len(channels) if channels else 0
        
        if channels:
            summary_sheet['A8'] = "Kanallardaǵı paydalanıwshılar sánı:"
            summary_sheet['B8'] = sum(channel[2] for channel in channels)
        
        # Adjust column widths for summary
        summary_sheet.column_dimensions['A'].width = 30
        summary_sheet.column_dimensions['B'].width = 15

        # Save the workbook
        wb.save(excel_file)

        # Prepare statistics message
        stats_message = "📊 Bot statistikası\n\n"
        stats_message += f"👥 Adminler: {len(ADMINS) + len([a for a in db_admins if str(a[0]) not in ADMINS])}\n"
        stats_message += f"👥 Gruppalar: {len(groups) if groups else 0}\n"
        stats_message += f"📢 Kanallar: {len(channels) if channels else 0}\n"
        stats_message += f"👤 Paydalanıwshılar: {len(users) if users else 0}\n"
        if groups:
            total_members = sum(group[2] for group in groups)
            stats_message += f"👥 Gruppalardaǵı paydalanıwshılar sánı: {total_members}\n"
        if channels:
            total_channel_members = sum(channel[2] for channel in channels)
            stats_message += f"📢 Kanallardaǵı paydalanıwshılar sánı: {total_channel_members}\n"

        # Send Excel file with caption
        with open(excel_file, 'rb') as file:
            await message.answer_document(
                document=file,
                caption=stats_message
            )

        # Clean up - delete the file after sending
        os.remove(excel_file)
        
        logging.info(f"Export completed successfully: {excel_file}")

    except Exception as e:
        logging.error(f"Error in export command: {e}")
        await message.answer("Qátelik júzege keldi. Keynenlew háreket etip kóriń.") 