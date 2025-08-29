from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext

from bot.database import requests as rq
from bot.aiogram_bot.misc.states import UseState
from bot.utils.parse_results import func_parse
from bot.utils.config import *

router = Router()

@router.message(F.text == "/start")
async def start_btn(message: types.Message, state: FSMContext, bot: Bot):
    user = await rq.add_user(message.from_user.id)
    print("USER START")
    if user and user.session_key:
        results, count_res = await func_parse(user.session_key)
        print(f"RES {results} COUNT {count_res}")
        if results and count_res:
            await message.answer(text=f"""Твои текущие результаты:

{results}
Как только появятся новые позиции, тебе придёт уведомление.""")
    elif not user:
        await bot.send_message(chat_id=ADMIN_ID, text=f"Новый пользователь ``` {message.from_user.full_name} ```")
        await message.answer(text="""Привет, пришли мне свою сессию чтобы я cмог увидеть твои результаты. Для этого:

1. Зайди на https://checkege.rustest.ru/exams с компьютера, зайди в свой аккаунт если еще не сделал этого.
2. Нажми F12 или Ctrl + Shift + I — откроется DevTools.
3. Перейди на вкладку Application.
4. Найди раздел "Cookies" или "Файлы cookie", раскрой его и выбери домен https://checkege.rustest.ru.
5. Ты увидишь таблицу со всеми cookies, тебе нужно найти name "Participant", скопировать его значение value и прислать мне.""", reply_markup=None)

        await state.set_state(UseState.session_key)
    else:
        #await bot.send_message(chat_id=ADMIN_ID, text=f"Новый пользователь ``` {message.from_user.full_name} ```")
        await message.answer(text="""Привет, пришли мне свою сессию чтобы я cмог увидеть твои результаты. Для этого:

1. Зайди на https://checkege.rustest.ru/exams с компьютера, зайди в свой аккаунт если еще не сделал этого.
2. Нажми F12 или Ctrl + Shift + I — откроется DevTools.
3. Перейди на вкладку Application.
4. Найди раздел "Cookies" или "Файлы cookie", раскрой его и выбери домен https://checkege.rustest.ru.
5. Ты увидишь таблицу со всеми cookies, тебе нужно найти name "Participant", скопировать его значение value и прислать мне.""",
                             reply_markup=None)

        await state.set_state(UseState.session_key)

@router.message(F.text == "/new_key")
async def start_btn(message: types.Message, state: FSMContext, bot: Bot):
    await state.set_state(UseState.session_key)
    await message.answer("Пришли новый куки ключ")

# удаление аккаунта из базы по его tg id, например: /delete 123
@router.message(F.text.startswith("/delete"))
async def delete_user(message: types.Message, state: FSMContext, bot: Bot):
    if message.from_user.id == ADMIN_ID:
        parts = message.text.split()
        if len(parts)==2:
            tg_id = int(parts[1])
            try:
                await rq.delete_user(tg_id)
            except:
                await message.answer("Ошибка")

# сохранение пользовательских куки
@router.message(UseState.session_key)
async def get_session(message: types.Message, state: FSMContext):
    await state.set_state(None)
    session_key = str(message.text)
    print(f"SESSION_KEY {session_key}")
    results, count_res = await func_parse(session_key)
    print(f"RES {results} COUNT {count_res}")
    if results and count_res:
        await message.answer(text=f"""Твоя сессия успешно импортирована, текущие результаты:

{results}
Как только появятся новые позиции, тебе придёт уведомление. По команде /start ты можешь проверить существующие данные.""")
        await rq.update_user_session(tg_id=message.from_user.id, count_res=count_res, session_key=session_key)
    else:
        await message.answer(text="Ваша сессия недействительна. Попробуй обновить страницу и скопируй еще раз.")
        await state.set_state(UseState.session_key)


@router.callback_query(F.data == "")
async def asdf(call: types.CallbackQuery, state: FSMContext):
    await call.answer()