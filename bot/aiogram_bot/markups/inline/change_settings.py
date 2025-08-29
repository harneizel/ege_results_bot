from aiogram import types

from bot.texts import CLICK_BTN

start_inlinekeyboard = types.InlineKeyboardMarkup(
    inline_keyboard=[
        [types.InlineKeyboardButton(text=CLICK_BTN, callback_data="click_btn")],
    ],
)

