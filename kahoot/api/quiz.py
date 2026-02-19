from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import Quiz
from kahoot.db.schema import QuizInputSchema, QuizOutSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

quiz_router = APIRouter(prefix='/quizzes', tags=['Quiz'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@quiz_router.post('/', response_model=QuizOutSchema)
async def create_quiz(quiz: QuizInputSchema, host_id: int, db: Session = Depends(get_db)):
    quiz_db = Quiz(
        title=quiz.title,
        description=quiz.description,
        created_by=host_id
    )
    db.add(quiz_db)
    db.commit()
    db.refresh(quiz_db)
    return quiz_db


@quiz_router.get('/', response_model=List[QuizOutSchema])
async def list_quizzes(db: Session = Depends(get_db)):
    return db.query(Quiz).all()


@quiz_router.get('/{quiz_id}', response_model=QuizOutSchema)
async def detail_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail='No such Quiz ')
    return quiz


@quiz_router.put('/{quiz_id}', response_model=dict)
async def update_quiz(quiz_id: int, quiz: QuizInputSchema, host_id: int, db: Session = Depends(get_db)):
    quiz_db = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz_db:
        raise HTTPException(status_code=404, detail='No such Quiz')
    if quiz_db.created_by != host_id:
        raise HTTPException(status_code=403, detail='It is not your Quiz')

    quiz_db.title = quiz.title
    quiz_db.description = quiz.description
    quiz_db.updated_at = datetime.utcnow()
    db.commit()
    return {'message': 'Quiz Update!'}


@quiz_router.delete('/{quiz_id}', response_model=dict)
async def delete_quiz(quiz_id: int, host_id: int, db: Session = Depends(get_db)):
    quiz_db = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz_db:
        raise HTTPException(status_code=404, detail='No such id')
    if quiz_db.created_by != host_id:
        raise HTTPException(status_code=403, detail='It is not your Quiz')

    db.delete(quiz_db)
    db.commit()
    return {'message': 'Quiz Deleted'}