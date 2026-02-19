from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import Question, Quiz
from kahoot.db.schema import QuestionInputSchema, QuestionOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List

question_router = APIRouter(prefix='/questions', tags=['Question'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@question_router.post('/', response_model=QuestionOutSchema)
async def create_question(question: QuestionInputSchema, db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.id == question.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail='Not found Quiz')

    question_db = Question(**question.dict())
    db.add(question_db)
    db.commit()
    db.refresh(question_db)
    return question_db


@question_router.get('/', response_model=List[QuestionOutSchema])
async def list_questions(db: Session = Depends(get_db)):
    return db.query(Question).all()


@question_router.get('/{question_id}', response_model=QuestionOutSchema)
async def detail_question(question_id: int, db: Session = Depends(get_db)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail='No such Question ')
    return question


@question_router.put('/{question_id}', response_model=dict)
async def update_question(question_id: int, question: QuestionInputSchema, db: Session = Depends(get_db)):
    question_db = db.query(Question).filter(Question.id == question_id).first()
    if not question_db:
        raise HTTPException(status_code=404, detail='NO such Question ')

    for key, value in question.dict().items():
        setattr(question_db, key, value)

    db.commit()
    db.refresh(question_db)
    return {'message': 'Question Update!'}


@question_router.delete('/{question_id}', response_model=dict)
async def delete_question(question_id: int, db: Session = Depends(get_db)):
    question_db = db.query(Question).filter(Question.id == question_id).first()
    if not question_db:
        raise HTTPException(status_code=404, detail='No such id')
    db.delete(question_db)
    db.commit()
    return {'message': 'Question Deleted!'}
