from sqlalchemy.orm import sessionmaker, session
from sqlalchemy.engine import create_engine
from sqlalchemy.ext.declarative import declarative_base


DB_URL = 'postgresql://postgres:040506@localhost/kahoot_is'
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()