from fastapi import FastAPI
from sqladmin import Admin
from kahoot.db.database import engine
from .views import (UserAdmin, QuizAdmin, QuestionAdmin, AnswerOptionAdmin,
                    GameSessionAdmin, PlayerAdmin, PlayerAnswerAdmin, GameEventAdmin,
                    GameSummaryAdmin, QuestionStatAdmin)

def setup_admin(app: FastAPI):
    admin = Admin(app, engine)
    admin.add_view(UserAdmin)
    admin.add_view(QuestionAdmin)
    admin.add_view(QuestionStatAdmin)
    admin.add_view(AnswerOptionAdmin)
    admin.add_view(GameSummaryAdmin)
    admin.add_view(GameEventAdmin)
    admin.add_view(GameSessionAdmin)
    admin.add_view(QuizAdmin)
    admin.add_view(PlayerAdmin)
    admin.add_view(PlayerAnswerAdmin)
