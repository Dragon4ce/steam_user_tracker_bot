from aiogram.fsm.state import State, StatesGroup


class UserCheckerState(StatesGroup):
    steamid = State()

