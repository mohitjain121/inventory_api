from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base



class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id = Column(Integer, primary_key = True)
    name = Column(String, unique = True)
    price = Column(Float)
    quantity = Column(Integer)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    owner = relationship("User", back_populates="items")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key = True, index = True)
    email = Column(String, unique = True)
    password = Column(String)

    items = relationship("InventoryItem", back_populates="owner")