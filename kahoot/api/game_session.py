from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import GameSession, Quiz
from kahoot.db.schema import GameSessionInputSchema, GameSessionOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List
import random
import string

game_session_router = APIRouter(prefix='/game_sessions', tags=['GameSession'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_pin():
    return ''.join(random.choices(string.digits, k=6))


@game_session_router.post('/', response_model=GameSessionOutSchema)
async def create_game_session(game_session: GameSessionInputSchema, host_id: int, db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.id == game_session.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail='Not found Quiz ')
    if quiz.created_by != host_id:
        raise HTTPException(status_code=403, detail='it is not your Quiz ')

    while True:
        pin = generate_pin()
        if not db.query(GameSession).filter(GameSession.pin_code == pin).first():
            break

    game_session_db = GameSession(
        quiz_id=game_session.quiz_id,
        host_id=host_id,
        pin_code=pin
    )
    db.add(game_session_db)
    db.commit()
    db.refresh(game_session_db)
    return game_session_db


@game_session_router.get('/', response_model=List[GameSessionOutSchema])
async def list_game_sessions(db: Session = Depends(get_db)):
    return db.query(GameSession).all()


@game_session_router.get('/{game_session_id}', response_model=GameSessionOutSchema)
async def detail_game_session(game_session_id: int, db: Session = Depends(get_db)):
    game_session = db.query(GameSession).filter(GameSession.id == game_session_id).first()
    if not game_session:
        raise HTTPException(status_code=404, detail='No such GameSession ')
    return game_session


@game_session_router.delete('/{game_session_id}', response_model=dict)
async def delete_game_session(game_session_id: int, db: Session = Depends(get_db)):
    game_session_db = db.query(GameSession).filter(GameSession.id == game_session_id).first()
    if not game_session_db:
        raise HTTPException(status_code=404, detail='No such id ')
    db.delete(game_session_db)
    db.commit()
    return {'message': 'GameSession Deleted!'}
