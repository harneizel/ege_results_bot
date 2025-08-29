from aiogram import types

from bot.texts import CLICK_BTN

main_keyboard = types.ReplyKeyboardMarkup(
    resize_keyboard=True,
    keyboard=[
        [types.KeyboardButton(text=CLICK_BTN)],
        [types.KeyboardButton(text=CLICK_BTN)]
    ]
)
