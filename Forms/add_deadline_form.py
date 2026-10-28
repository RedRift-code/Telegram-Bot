from aiogram.fsm.state import State, StatesGroup

class Add_Deadline_Form(StatesGroup):
    title = State()
    description = State()
    due_date = State()