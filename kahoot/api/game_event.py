from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import GameEvent, GameSession
from kahoot.db.schema import GameEventInputSchema, GameEventOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

game_event_router = APIRouter(prefix='/game_events', tags=['GameEvent'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@game_event_router.post('/', response_model=GameEventOutSchema)
async def create_game_event(game_event: GameEventInputSchema, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.id == game_event.game_session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail='GameSession табылган жок')

    game_event_db = GameEvent(**game_event.dict())
    db.add(game_event_db)
    db.commit()
    db.refresh(game_event_db)
    return game_event_db


@game_event_router.get('/', response_model=List[GameEventOutSchema])
async def list_game_events(db: Session = Depends(get_db)):
    return db.query(GameEvent).all()


@game_event_router.get('/{game_event_id}', response_model=GameEventOutSchema)
async def detail_game_event(game_event_id: int, db: Session = Depends(get_db)):
    game_event = db.query(GameEvent).filter(GameEvent.id == game_event_id).first()
    if not game_event:
        raise HTTPException(status_code=404, detail='No such GameEvent ')
    return game_event


@game_event_router.delete('/{game_event_id}', response_model=dict)
async def delete_game_event(game_event_id: int, db: Session = Depends(get_db)):
    game_event_db = db.query(GameEvent).filter(GameEvent.id == game_event_id).first()
    if not game_event_db:
        raise HTTPException(status_code=404, detail='No such id ')
    db.delete(game_event_db)
    db.commit()
    return {'message': 'GameEvent Deleted'}
