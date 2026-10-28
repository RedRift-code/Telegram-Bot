from aiogram.fsm.state import State, StatesGroup

class Add_Expenses_Form(StatesGroup):
    title = State()
    limit = State()
    balance = State()