import logging

from aiogram import Dispatcher, Bot
from aiogram.fsm.storage.memory import MemoryStorage

from bot.aiogram_bot.misc.filters import register_filters
from bot.aiogram_bot.misc.middlewares import register_middlewares
from bot.database.models import on_startup_database
from bot.utils.config import TG_TOKEN, TIMEZONE
import random
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta
import pytz
from bot.database import requests as rq
from bot.utils.parse_results import func_parse
from apscheduler.triggers.date import DateTrigger
from bot.utils.config import ADMIN_ID


moscow_tz = pytz.timezone(TIMEZONE)
scheduler = AsyncIOScheduler(timezone=moscow_tz)

async def aiogram_on_startup(bot: Bot):
    await on_startup_database()

    bot_info = await bot.get_me()
    logging.info("Bot has been started! -> @" + str(bot_info.username))


def register_routers(dp: Dispatcher):
    """
    Registering routers
    """
    from bot.aiogram_bot.handlers import menu
    dp.include_routers(
        menu.router,
    )



async def aiogram_start():
    bot = Bot(token=TG_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    register_middlewares(dp)
    register_filters(dp)

    # планирование задачи

    #scheduler = AsyncIOScheduler(timezone=moscow_tz)
    print('запускаю задачу')
    scheduler.add_job(check_results, trigger=DateTrigger(run_date=datetime.now()), kwargs={'bot': bot})
    scheduler.start()

    register_routers(dp)
    await aiogram_on_startup(bot)
    await dp.start_polling(bot)


async def check_results(bot: Bot):
    try:
        print("checking results", flush=True)

        users = await rq.get_active_users()
        for user in users:
            try:
                if user.session_key:
                    results, count_res = await func_parse(user.session_key)
                    if results and count_res:
                        print(f"now_result {count_res} {user.last_result_count}")
                        if count_res > user.last_result_count:
                            await bot.send_message(chat_id=user.tg_id, text=f"""НОВЫЙ РЕЗУЛЬТАТ

                                {results}""")
                            await rq.update_results_count(tg_id=user.tg_id, count_res=count_res)
                    else:
                        await rq.deactivate_session(tg_id=user.tg_id)
                        await bot.send_message(chat_id=user.tg_id,
                                               text="Твоя сессия неактивна, пропиши /start, обнови страницу в браузере и пришли сессию еще раз.")
            except Exception as e:
                print(f"user error interval {e}")
                #await bot.send_message(chat_id=ADMIN_ID, text=f"error {e}")
    except Exception as e:
        print(f"GLOBAL ERROR {e}")

    # Запланировать следующую итерацию
    next_interval = random.randint(40, 65)
    next_time = datetime.now() + timedelta(seconds=next_interval)
    scheduler.add_job(
        check_results,
        trigger=DateTrigger(run_date=next_time),
        kwargs={'bot': bot}
    )