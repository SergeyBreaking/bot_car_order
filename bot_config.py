from aiogram import Bot, Dispatcher
from aiogram.contrib.fsm_storage.memory import MemoryStorage

TOKEN = '6444977988:AAHxKh2LJ1DlE2RfjDnPC7-cTg6luxNa8aw'
# TOKEN = '6316259461:AAE1zs10tJ-afTvQoOIgMIIBCNuWSp5gnXA' #local
bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
