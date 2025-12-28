from sqlalchemy import Column, Integer, String, Text, Float
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class VocaLabels(Base):
    __tablename__ = "voca_labels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String(50), nullable=False)
    pos = Column(String(20))
    meaning = Column(Text)
    field = Column(String(50))
    difficulty = Column(Float)
    assigned_age = Column(Integer)
    embedding = Column(Vector(768))

    def __repr__(self):
        return f"<VocaLabels(word='{self.word}', age={self.assigned_age})>"