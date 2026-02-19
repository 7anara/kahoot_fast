from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import PlayerAnswer, Player, AnswerOption
from kahoot.db.schema import PlayerAnswerInputSchema, PlayerAnswerOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

player_answer_router = APIRouter(prefix='/player_answers', tags=['PlayerAnswer'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@player_answer_router.post('/', response_model=PlayerAnswerOutSchema)
async def create_player_answer(player_answer: PlayerAnswerInputSchema, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.id == player_answer.player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail='NOt found Player')

    option = db.query(AnswerOption).filter(AnswerOption.id == player_answer.selected_option_id).first()
    if not option:
        raise HTTPException(status_code=404, detail='Not found AnswerOption')

    player_answer_db = PlayerAnswer(
        game_session_id=player_answer.game_session_id,
        player_id=player_answer.player_id,
        question_id=player_answer.question_id,
        selected_option_id=player_answer.selected_option_id,
        response_time_ms=player_answer.response_time_ms,
        is_correct=option.is_correct,
        points_awarded=0
    )
    db.add(player_answer_db)
    db.commit()
    db.refresh(player_answer_db)
    return player_answer_db


@player_answer_router.get('/', response_model=List[PlayerAnswerOutSchema])
async def list_player_answers(db: Session = Depends(get_db)):
    return db.query(PlayerAnswer).all()


@player_answer_router.get('/{player_answer_id}', response_model=PlayerAnswerOutSchema)
async def detail_player_answer(player_answer_id: int, db: Session = Depends(get_db)):
    player_answer = db.query(PlayerAnswer).filter(PlayerAnswer.id == player_answer_id).first()
    if not player_answer:
        raise HTTPException(status_code=404, detail='No such PlayerAnswer')
    return player_answer


@player_answer_router.delete('/{player_answer_id}', response_model=dict)
async def delete_player_answer(player_answer_id: int, db: Session = Depends(get_db)):
    player_answer_db = db.query(PlayerAnswer).filter(PlayerAnswer.id == player_answer_id).first()
    if not player_answer_db:
        raise HTTPException(status_code=404, detail='No such id')
    db.delete(player_answer_db)
    db.commit()
    return {'message': 'PlayerAnswer Deleted'}
