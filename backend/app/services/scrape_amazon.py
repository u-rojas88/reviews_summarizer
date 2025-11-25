from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
from ..core.settings import settings
import json

@dataclass
class ExtractedReview:
    title: Optional[str]
    body: str
    rating: Optional[float]
    author: Optional[str]

def extract_reviews_from_url(url: str, max_reviews: int = 20) -> List[ExtractedReview]:
    reviews: List[ExtractedReview] = []
    with open(settings.dataset_url, "r") as f:
        for i, v in enumerate(f, 1):
            row = json.loads(v)
            if row.get("asin") == url:
                review = ExtractedReview(
                            title=row.get("title"),
                            body=row.get("text"),
                            rating=row.get("rating"),
                            author=row.get("user_id"),
                        )
                reviews.append(review)
            if len(reviews) > max_reviews:
                break
    print(f"{len(reviews)} reviews found")
    return reviews
