import uuid
from datetime import datetime, date
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, Date, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from enum import Enum as PyEnum
from typing import Optional, List
from sqlalchemy.dialects.postgresql import UUID
from .database import Base


class QuestionType(str, PyEnum):
    choice = "choice"
    true_false = "true_false"
    speed_bonus = "speed_bonus"


class GameStatus(str, PyEnum):
    waiting = "waiting"
    active = "active"
    finished = "finished"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    quizzes: Mapped[List["Quiz"]] = relationship(back_populates="creator", cascade="all, delete-orphan")
    game_sessions: Mapped[List["GameSession"]] = relationship(back_populates="host", cascade="all, delete-orphan")
    user_token: Mapped[List["RefreshToken"]] = relationship(back_populates="token_user", cascade="all, delete-orphan")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    token: Mapped[str] = mapped_column(String)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    token_user: Mapped["User"] = relationship(back_populates="user_token")


class Quiz(Base):
    __tablename__ = "quizzes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    creator: Mapped["User"] = relationship(back_populates="quizzes")
    questions: Mapped[List["Question"]] = relationship(back_populates="quiz", cascade="all, delete-orphan")
    game_sessions: Mapped[List["GameSession"]] = relationship(back_populates="quiz", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[QuestionType] = mapped_column(Enum(QuestionType), default=QuestionType.choice)
    time_limit_sec: Mapped[int] = mapped_column(Integer, default=30)
    points_base: Mapped[int] = mapped_column(Integer, default=100)
    order_index: Mapped[int] = mapped_column(Integer)

    quiz: Mapped["Quiz"] = relationship(back_populates="questions")
    answer_options: Mapped[List["AnswerOption"]] = relationship(back_populates="question", cascade="all, delete-orphan")
    stats: Mapped[Optional["QuestionStat"]] = relationship(back_populates="question", cascade="all, delete-orphan", uselist=False)


class AnswerOption(Base):
    __tablename__ = "answer_options"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(String, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)

    question: Mapped["Question"] = relationship(back_populates="answer_options")


class GameSession(Base):
    __tablename__ = "game_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id", ondelete="CASCADE"))
    host_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    pin_code: Mapped[str] = mapped_column(String(6), unique=True, nullable=False)
    status: Mapped[GameStatus] = mapped_column(Enum(GameStatus), default=GameStatus.waiting)
    current_question_index: Mapped[int] = mapped_column(Integer, default=0)
    question_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    quiz: Mapped["Quiz"] = relationship(back_populates="game_sessions")
    host: Mapped["User"] = relationship(back_populates="game_sessions")
    players: Mapped[List["Player"]] = relationship(back_populates="game_session", cascade="all, delete-orphan")
    events: Mapped[List["GameEvent"]] = relationship(back_populates="game_session", cascade="all, delete-orphan")
    summary: Mapped[Optional["GameSummary"]] = relationship(back_populates="game_session", uselist=False,
                                                            cascade="all, delete-orphan")


class Player(Base):
    __tablename__ = "players"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    game_session_id: Mapped[int] = mapped_column(ForeignKey("game_sessions.id", ondelete="CASCADE"))
    nickname: Mapped[str] = mapped_column(String(30), unique=True)
    total_score: Mapped[int] = mapped_column(Integer, default=0)
    connected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    game_session: Mapped["GameSession"] = relationship(back_populates="players")
    answers: Mapped[List["PlayerAnswer"]] = relationship(back_populates="player", cascade="all, delete-orphan")


class PlayerAnswer(Base):
    __tablename__ = "player_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_session_id: Mapped[int] = mapped_column(ForeignKey("game_sessions.id", ondelete="CASCADE"))
    player_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id", ondelete="CASCADE"))
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    selected_option_id: Mapped[int] = mapped_column(ForeignKey("answer_options.id", ondelete="CASCADE"))
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    response_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    points_awarded: Mapped[int] = mapped_column(Integer, default=0)

    player: Mapped["Player"] = relationship(back_populates="answers")


class GameEvent(Base):
    __tablename__ = "game_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_session_id: Mapped[int] = mapped_column(ForeignKey("game_sessions.id", ondelete="CASCADE"))
    event_type: Mapped[str] = mapped_column(String)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    game_session: Mapped["GameSession"] = relationship(back_populates="events")


class GameSummary(Base):
    __tablename__ = "game_summaries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_session_id: Mapped[int] = mapped_column(ForeignKey("game_sessions.id", ondelete="CASCADE"))
    total_players: Mapped[int] = mapped_column(Integer, default=0)
    winner_nickname: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    average_score: Mapped[float] = mapped_column(Integer, default=0)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    game_session: Mapped["GameSession"] = relationship(back_populates="summary")


class QuestionStat(Base):
    __tablename__ = "question_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), unique=True)
    times_answered: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    average_time_ms: Mapped[int] = mapped_column(Integer, default=0)

    question: Mapped["Question"] = relationship(back_populates="stats")
