from __future__ import annotations
from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, AnyHttpUrl
from sqlmodel import select
from ..db.session import get_session
from ..db.models import Product, Review, Summary
from ..services.scrape_amazon import extract_reviews_from_url
from ..services.llama_client import summarize_reviews_async

router = APIRouter(tags=["analyze"])


class AnalyzeRequest(BaseModel):
    url: str
    max_reviews: int = 20


class AnalyzeResponse(BaseModel):
    product_id: int
    pros: str
    cons: str
    summary: str
    sentiment_score: float


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_url(payload: AnalyzeRequest) -> AnalyzeResponse:
    # Extract
    extracted = extract_reviews_from_url(str(payload.url), max_reviews=payload.max_reviews)
    if not extracted:
        raise HTTPException(status_code=422, detail="No reviews found on the provided URL")

    reviews_text = [r.body for r in extracted]

    # Persist product and raw reviews
    with get_session() as session:
        product = Product(url=str(payload.url))
        session.add(product)
        session.commit()
        session.refresh(product)
        
        # Store the ID to avoid detached instance issues
        product_id = product.id

        for r in extracted:
            session.add(
                Review(
                    product_id=product_id,  # type: ignore[arg-type]
                    title=r.title,
                    body=r.body,
                    rating=r.rating,
                    author=r.author,
                )
            )
        session.commit()

    # Summarize
    summary = summarize_reviews_async(reviews_text)

    # Persist summary
    with get_session() as session:
        db_summary = Summary(
            product_id=product_id,  # type: ignore[arg-type]
            pros=summary.pros,
            cons=summary.cons,
            summary=summary.summary,
            sentiment_score=summary.sentiment_score,
        )
        session.add(db_summary)
        session.commit()
    print(db_summary)
    print(summary)
    return AnalyzeResponse(
        product_id=product_id,  # type: ignore[arg-type]
        pros=summary.pros,
        cons=summary.cons,
        summary=summary.summary,
        sentiment_score=summary.sentiment_score,
    )


class ProductSummary(BaseModel):
    product_id: int
    url: str
    title: Optional[str]
    pros: Optional[str]
    cons: Optional[str]
    summary: Optional[str]
    sentiment_score: Optional[float]


@router.get("/products/{product_id}", response_model=ProductSummary)
async def get_product(product_id: int) -> ProductSummary:
    with get_session() as session:
        product = session.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        stmt = select(Summary).where(Summary.product_id == product.id)
        db_summary = session.exec(stmt).first()

        return ProductSummary(
            product_id=product.id,  # type: ignore[arg-type]
            url=product.url,
            title=product.title,
            pros=(db_summary.pros if db_summary else None),
            cons=(db_summary.cons if db_summary else None),
            summary=(db_summary.summary if db_summary else None),
            sentiment_score=(db_summary.sentiment_score if db_summary else None),
        )


class ProductListItem(BaseModel):
    product_id: int
    url: str


@router.get("/history", response_model=List[ProductListItem])
async def list_history() -> List[ProductListItem]:
    with get_session() as session:
        products = session.exec(select(Product).order_by(Product.created_at.desc())).all()
        print(products)
        return [ProductListItem(product_id=p.id, url=p.url) for p in products]
