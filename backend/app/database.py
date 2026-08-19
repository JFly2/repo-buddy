from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.DATABASE_URL) #db connection

SessionLocal = sessionmaker ( #DB Context
    bind=engine,
    autoflush=False,
    autocommit=False
)

class Base(DeclarativeBase): #ORM model base
    pass

def get_db():
    db = SessionLocal() #DBContext factory/config

    try:
        yield db
    finally:
        db.close()


