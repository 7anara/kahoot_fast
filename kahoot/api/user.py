from fastapi import HTTPException, Depends, APIRouter
from kahoot.db.models import User
from kahoot.db.schema import UserRegisterSchema
from kahoot.db.database import SessionLocal
from sqlalchemy.orm import Session
from .auth import hash_password

user_router = APIRouter(prefix='/users', tags=['User'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@user_router.get('/')
async def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@user_router.get('/{user_id}')
async def detail_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail='No such id')
    return user

@user_router.put('/{user_id}', response_model=dict)
def update_user(
    user_id: int,
    user: UserRegisterSchema,
    db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()

    if not user_db:
        raise HTTPException(status_code=404, detail='no such profile')

    for key, value in user.dict().items():
        if key != 'password':
            setattr(user_db, key, value)

    if user.password:
        user_db.password = hash_password(user.password)

    db.commit()
    db.refresh(user_db)

    return {'message': 'changed profile'}

@user_router.delete('/{user_id}', response_model=dict)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail='No such id')
    db.delete(user_db)
    db.commit()
    return {'message': 'User Deleted!'}
