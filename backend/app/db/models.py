#from __future__ import annotations
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy.orm import Mapped


class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str
    title: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    reviews: Mapped[List["Review"]] = Relationship(back_populates="product")
    summary: Mapped[Optional["Summary"]] = Relationship(back_populates="product")


class Review(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    title: Optional[str] = None
    body: str
    rating: Optional[float] = None
    author: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    product: Mapped["Product"] = Relationship(back_populates="reviews")


class Summary(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id", unique=True)
    pros: str
    cons: str
    summary: str
    sentiment_score: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

    product: Mapped["Product"] = Relationship(back_populates="summary")
