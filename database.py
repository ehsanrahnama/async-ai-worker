from sqlalchemy import create_engine, Column, String, Integer, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


SQLALCHEMY_DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, index=True) # Task ID
    status = Column(String, default="Pending")        # Pending, Processing, Completed, Failed
    result = Column(Text, nullable=True)              # Result or error message
    file_path = Column(String, nullable=True)         # Path to the associated file

def init_db():
    Base.metadata.create_all(bind=engine)