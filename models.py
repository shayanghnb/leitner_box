from database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import init_db

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)

    cards = relationship("Card", back_populates="owner")


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    slot_number = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.now)
    last_review_date = Column(DateTime, default=datetime.now)
    next_review_date = Column(DateTime, default=datetime.now)

    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="cards")

init_db()