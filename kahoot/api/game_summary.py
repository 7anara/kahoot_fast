from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import GameSummary
from kahoot.db.schema import GameSummaryOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

game_summary_router = APIRouter(prefix='/game_summaries', tags=['GameSummary'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@game_summary_router.get('/', response_model=List[GameSummaryOutSchema])
async def list_game_summaries(db: Session = Depends(get_db)):
    return db.query(GameSummary).all()


@game_summary_router.get('/{game_summary_id}', response_model=GameSummaryOutSchema)
async def detail_game_summary(game_summary_id: int, db: Session = Depends(get_db)):
    game_summary = db.query(GameSummary).filter(GameSummary.id == game_summary_id).first()
    if not game_summary:
        raise HTTPException(status_code=404, detail='Not found GameSummary ')
    return game_summary


@game_summary_router.delete('/{game_summary_id}', response_model=dict)
async def delete_game_summary(game_summary_id: int, db: Session = Depends(get_db)):
    game_summary_db = db.query(GameSummary).filter(GameSummary.id == game_summary_id).first()
    if not game_summary_db:
        raise HTTPException(status_code=404, detail='No such id ')
    db.delete(game_summary_db)
    db.commit()
    return {'message': 'GameSummary Deleted'}
