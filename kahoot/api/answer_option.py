from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import AnswerOption
from kahoot.db.schema import AnswerOptionInputSchema, AnswerOptionOutSchema, AnswerOptionHostSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

answer_option_router = APIRouter(prefix='/answer_options', tags=['AnswerOption'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@answer_option_router.post('/', response_model=AnswerOptionHostSchema)
async def create_answer_option(answer_option: AnswerOptionInputSchema, db: Session = Depends(get_db)):
    answer_option_db = AnswerOption(**answer_option.dict())
    db.add(answer_option_db)
    db.commit()
    db.refresh(answer_option_db)
    return answer_option_db


@answer_option_router.get('/', response_model=List[AnswerOptionOutSchema])
async def list_answer_options(db: Session = Depends(get_db)):
    return db.query(AnswerOption).all()


@answer_option_router.get('/{answer_option_id}', response_model=AnswerOptionOutSchema)
async def detail_answer_option(answer_option_id: int, db: Session = Depends(get_db)):
    answer_option = db.query(AnswerOption).filter(AnswerOption.id == answer_option_id).first()
    if not answer_option:
        raise HTTPException(status_code=404, detail='No such AnswerOption ')
    return answer_option


@answer_option_router.put('/{answer_option_id}', response_model=dict)
async def update_answer_option(answer_option_id: int, answer_option: AnswerOptionInputSchema, db: Session = Depends(get_db)):
    answer_option_db = db.query(AnswerOption).filter(AnswerOption.id == answer_option_id).first()
    if not answer_option_db:
        raise HTTPException(status_code=404, detail='No such AnswerOption ')

    for key, value in answer_option.dict().items():
        setattr(answer_option_db, key, value)

    db.commit()
    db.refresh(answer_option_db)
    return {'message': 'AnswerOption update'}


@answer_option_router.delete('/{answer_option_id}', response_model=dict)
async def delete_answer_option(answer_option_id: int, db: Session = Depends(get_db)):
    answer_option_db = db.query(AnswerOption).filter(AnswerOption.id == answer_option_id).first()
    if not answer_option_db:
        raise HTTPException(status_code=404, detail='No such id')

    db.delete(answer_option_db)
    db.commit()
    return {'message': 'AnswerOption deleted!'}
