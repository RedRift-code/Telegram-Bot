from aiogram.fsm.state import State, StatesGroup

class Add_Task_Form(StatesGroup):
    title = State()
    description = State()
    priority = State()