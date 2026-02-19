from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import QuestionStat, Question
from kahoot.db.schema import QuestionStatOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

question_stat_router = APIRouter(prefix='/question_stats', tags=['QuestionStat'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@question_stat_router.post('/', response_model=QuestionStatOutSchema)
async def create_question_stat(question_id: int, db: Session = Depends(get_db)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail='Not found Question')

    question_stat_db = QuestionStat(question_id=question_id)
    db.add(question_stat_db)
    db.commit()
    db.refresh(question_stat_db)
    return question_stat_db


@question_stat_router.get('/', response_model=List[QuestionStatOutSchema])
async def list_question_stats(db: Session = Depends(get_db)):
    return db.query(QuestionStat).all()


@question_stat_router.get('/{question_stat_id}', response_model=QuestionStatOutSchema)
async def detail_question_stat(question_stat_id: int, db: Session = Depends(get_db)):
    question_stat = db.query(QuestionStat).filter(QuestionStat.id == question_stat_id).first()
    if not question_stat:
        raise HTTPException(status_code=404, detail='NO such QuestionStat')
    return question_stat


@question_stat_router.delete('/{question_stat_id}', response_model=dict)
async def delete_question_stat(question_stat_id: int, db: Session = Depends(get_db)):
    question_stat_db = db.query(QuestionStat).filter(QuestionStat.id == question_stat_id).first()
    if not question_stat_db:
        raise HTTPException(status_code=404, detail='No such id ')
    db.delete(question_stat_db)
    db.commit()
    return {'message': 'QuestionStat Deleted'}
