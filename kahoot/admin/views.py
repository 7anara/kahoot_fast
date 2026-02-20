from sqladmin import ModelView
from kahoot.db.models import (User, Quiz, Question, AnswerOption,
                               GameSession, GameEvent, GameSummary,
                              Player, PlayerAnswer, QuestionStat)

class UserAdmin(ModelView, model=User):
    column_list = [
        User.id,
        User.username,
        User.email,
        User.password,
        User.created_at,

    ]
    name = 'User'
    name_plural = 'Users'

class QuizAdmin(ModelView, model=Quiz):
    column_list = [
        Quiz.id,
        Quiz.title,
        Quiz.description,
        Quiz.created_by,
        Quiz.created_at,
        Quiz.updated_at,

    ]

class QuestionAdmin(ModelView, model=Question):
    column_list = [
        Question.id,
        Question.quiz_id,
        Question.text,
        Question.type,
        Question.time_limit_sec,
        Question.points_base,
        Question.order_index,

    ]

class AnswerOptionAdmin(ModelView, model=AnswerOption):
    column_list = [
        AnswerOption.id,
        AnswerOption.question_id,
        AnswerOption.text,
        AnswerOption.is_correct,

    ]

class GameSessionAdmin(ModelView, model=GameSession):
    column_list = [
        GameSession.id,
        GameSession.quiz_id,
        GameSession.host_id,
        GameSession.pin_code,
        GameSession.status,
        GameSession.current_question_index,
        GameSession.question_started_at,
        GameSession.created_at,
        GameSession.finished_at,

    ]

class PlayerAdmin(ModelView, model=Player):
    column_list = [
        Player.id,
        Player.game_session_id,
        Player.nickname,
        Player.total_score,
        Player.connected_at,

    ]

class PlayerAnswerAdmin(ModelView, model=PlayerAnswer):
    column_list = [
        PlayerAnswer.id,
        PlayerAnswer.game_session_id,
        PlayerAnswer.player_id,
        PlayerAnswer.question_id,
        PlayerAnswer.selected_option_id,
        PlayerAnswer.answered_at,
        PlayerAnswer.response_time_ms,
        PlayerAnswer.is_correct,
        PlayerAnswer.points_awarded,

    ]

class GameEventAdmin(ModelView, model=GameEvent):
    column_list = [
        GameEvent.id,
        GameEvent.game_session_id,
        GameEvent.event_type,
        GameEvent.description,
        GameEvent.created_at,

    ]

class GameSummaryAdmin(ModelView, model=GameSummary):
    column_list = [
        GameSummary.id,
        GameSummary.game_session_id,
        GameSummary.total_players,
        GameSummary.winner_nickname,
        GameSummary.average_score,
        GameSummary.created_at,

    ]

class QuestionStatAdmin(ModelView, model=QuestionStat):
    column_list = [
        QuestionStat.id,
        QuestionStat.question_id,
        QuestionStat.times_answered,
        QuestionStat.correct_count,
        QuestionStat.average_time_ms,

    ]