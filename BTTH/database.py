from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB_URL = "mysql+pymysql://root:zimii!god101010@localhost:3306/student_db"

engine = create_engine(DB_URL)

Base = declarative_base()

LocalSession = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)

def get_db():
    db = LocalSession
    try:
        yield db
    finally:
        db.close