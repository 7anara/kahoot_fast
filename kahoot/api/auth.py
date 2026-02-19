from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from kahoot.db.database import SessionLocal
from kahoot.db.models import User, RefreshToken
from kahoot.db.schema import UserRegisterSchema, UserLoginSchema, TokenSchema
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from kahoot.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_LIFETIME, REFRESH_TOKEN_LIFETIME

auth_router = APIRouter(prefix='/auth', tags=['Auth'])
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)


def create_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    to_encode.update({"exp": datetime.utcnow() + expires_delta})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


@auth_router.post('/register', response_model=dict)
async def register(user: UserRegisterSchema, db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail='Username or email such')

    user_db = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password)
    )
    db.add(user_db)
    db.commit()
    return {'message': 'Registered!'}


@auth_router.post('/login', response_model=TokenSchema)
async def login(user: UserLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.username == user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(status_code=401, detail='Incorrect information')

    access_token = create_token({'sub': user_db.username}, timedelta(minutes=ACCESS_TOKEN_LIFETIME))
    refresh_token = create_token({'sub': user_db.username}, timedelta(days=REFRESH_TOKEN_LIFETIME))

    db.add(RefreshToken(user_id=user_db.id, token=refresh_token))
    db.commit()

    return {'access_token': access_token, 'refresh_token': refresh_token, 'token_type': 'Bearer'}


@auth_router.post('/logout', response_model=dict)
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token:
        raise HTTPException(status_code=401, detail='Not found Token ')
    db.delete(token)
    db.commit()
    return {'message': 'Logout!'}


@auth_router.post('/refresh', response_model=dict)
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token:
        raise HTTPException(status_code=401, detail='Not found Token')

    access_token = create_token({'sub': str(token.user_id)}, timedelta(minutes=ACCESS_TOKEN_LIFETIME))
    return {'access_token': access_token, 'token_type': 'Bearer'}
