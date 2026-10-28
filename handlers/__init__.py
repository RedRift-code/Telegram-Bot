from handlers.start import router as start_router
from handlers.tasks.tasks import router as tasks_router
from handlers.tasks.add_task import router as add_task_router
from handlers.tasks.remove_task import router as remove_task_router
from handlers.about import router as about_router
from handlers.deadlines.deadlines import router as deadlines_router
from handlers.deadlines.add_deadline import router as add_deadline_router
from handlers.deadlines.remove_deadline import router as remove_deadline_router
from handlers.expenses.expenses import router as expenses_router
from handlers.expenses.add_expenses import router as add_expenses_router
from handlers.expenses.remove_expenses import router as remove_expenses_router
from handlers.expenses.edit_expenses import router as edit_expenses_router
from handlers.statistics import router as statistics_router

routers = [start_router, tasks_router, add_task_router, remove_task_router, about_router, deadlines_router, add_deadline_router, remove_deadline_router, expenses_router, add_expenses_router, remove_expenses_router, edit_expenses_router, statistics_router]
__all__ = ['routers']