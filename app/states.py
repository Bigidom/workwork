from aiogram.fsm.state import StatesGroup, State

class FilterState(StatesGroup):
    choosing_type = State()
    choosing_color = State()
    choosing_format = State()
    awaiting_code = State()  # исправлено имя на ожидаемое в handlers.py
