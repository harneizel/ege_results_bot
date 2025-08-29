from aiogram.fsm.state import StatesGroup, State

class UseState(StatesGroup):
    session_key = State()


class OneMoreState(StatesGroup):
    something = State()

