from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID
from .models import  GameStatus, QuestionType


class UserRegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLoginSchema(BaseModel):
    username: str
    password: str


class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


class QuizInputSchema(BaseModel):
    title: str
    description: Optional[str] = None

class QuizOutSchema(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_by: int
    created_at: datetime
    updated_at: datetime

class QuestionInputSchema(BaseModel):
    quiz_id: int
    text: str
    type: QuestionType = QuestionType.choice
    time_limit_sec: int = 30
    points_base: int = 100
    order_index: int


class QuestionOutSchema(BaseModel):
    id: int
    quiz_id: int
    text: str
    type: QuestionType
    time_limit_sec: int
    points_base: int
    order_index: int

class AnswerOptionInputSchema(BaseModel):
    question_id: int
    text: str
    is_correct: bool = False

class AnswerOptionOutSchema(BaseModel):
    id: int
    question_id: int
    text: str

class AnswerOptionHostSchema(BaseModel):
    id: int
    question_id: int
    text: str
    is_correct: bool

    class Config:
        from_attributes = True

class GameSessionInputSchema(BaseModel):
    quiz_id: int


class GameSessionOutSchema(BaseModel):
    id: int
    quiz_id: int
    host_id: int
    pin_code: str
    status: GameStatus
    current_question_index: int
    created_at: datetime
    finished_at: Optional[datetime] = None

class PlayerJoinSchema(BaseModel):
    pin_code: str
    nickname: str

class PlayerOutSchema(BaseModel):
    id: UUID
    game_session_id: int
    nickname: str
    total_score: int
    connected_at: datetime

class PlayerAnswerInputSchema(BaseModel):
    game_session_id: int
    player_id: UUID
    question_id: int
    selected_option_id: int
    response_time_ms: int = 0

class PlayerAnswerOutSchema(BaseModel):
    id: int
    player_id: UUID
    question_id: int
    selected_option_id: int
    is_correct: bool
    points_awarded: int
    response_time_ms: int
    answered_at: datetime

class GameEventInputSchema(BaseModel):
    game_session_id: int
    event_type: str
    description: Optional[str] = None


class GameEventOutSchema(BaseModel):
    id: int
    game_session_id: int
    event_type: str
    description: Optional[str]
    created_at: datetime

class GameSummaryOutSchema(BaseModel):
    id: int
    game_session_id: int
    total_players: int
    winner_nickname: Optional[str]
    average_score: float
    created_at: datetime

class QuestionStatOutSchema(BaseModel):
    id: int
    question_id: int
    times_answered: int
    correct_count: int
    average_time_ms: int

