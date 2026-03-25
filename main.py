import aiogram
import logging
# from database import create_all_tables
from aiogram.types import BotCommand, BotCommandScopeDefault
from bot_config import bot, dp


async def set_bot_menu(dp: bot):
    await bot.set_my_commands(
        commands=[
            # BotCommand("help", "🆘Помощь"),
            BotCommand('start', "⭐️Запуск / перезапуск"),
            BotCommand('buy', '⚡️Хочешь такого же бота?')
        ],
        scope=types.BotCommandScopeAllPrivateChats(type='all_private_chats'),
    )


if __name__ == '__main__':
    # create_all_tables()
    from message_handlers import *

    logging.basicConfig(level=logging.INFO)
    executor.start_polling(dp, on_startup=set_bot_menu, skip_updates=True)
