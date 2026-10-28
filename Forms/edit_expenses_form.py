from aiogram.fsm.state import State, StatesGroup

class Edit_Expenses_Form(StatesGroup):
    num = State()
    add_to_the_balance = State()
    subtract_from_balance = State()
    balance = State()