from aiogram import types


async def set_default_commands(dp):
    await dp.bot.set_my_commands(
        [
            types.BotCommand("start", "Bottı iske túsiriw yamasa gruppanı dizimge alıw"),
            types.BotCommand("export", "Gruppalar hám paydalanıwshılar haqqında maǵlıwmat alıw"),
            types.BotCommand("broadcast", "Gruppalarǵa xabar tarqatıw"),
        ]
    )
