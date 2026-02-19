from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import Player, GameSession
from kahoot.db.schema import PlayerJoinSchema, PlayerOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List
import uuid

player_router = APIRouter(prefix='/players', tags=['Player'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@player_router.post('/', response_model=PlayerOutSchema)
async def join_player(player: PlayerJoinSchema, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.pin_code == player.pin_code).first()
    if not session:
        raise HTTPException(status_code=404, detail='Incorrect PIN')

    existing = db.query(Player).filter(
        Player.game_session_id == session.id,
        Player.nickname == player.nickname
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail='Such nickname')

    player_db = Player(
        id=uuid.uuid4(),
        game_session_id=session.id,
        nickname=player.nickname
    )
    db.add(player_db)
    db.commit()
    db.refresh(player_db)
    return player_db


@player_router.get('/', response_model=List[PlayerOutSchema])
async def list_players(db: Session = Depends(get_db)):
    return db.query(Player).all()


@player_router.get('/{player_id}', response_model=PlayerOutSchema)
async def detail_player(player_id: uuid.UUID, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail='No such Player')
    return player


@player_router.delete('/{player_id}', response_model=dict)
async def delete_player(player_id: uuid.UUID, db: Session = Depends(get_db)):
    player_db = db.query(Player).filter(Player.id == player_id).first()
    if not player_db:
        raise HTTPException(status_code=404, detail='No such id ')
    db.delete(player_db)
    db.commit()
    return {'message': 'Player Deleted!'}
