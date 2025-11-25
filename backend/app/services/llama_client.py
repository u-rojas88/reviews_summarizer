from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any
import json
import re
from transformers import pipeline
from ..core.settings import settings


@dataclass
class LlamaSummary:
    pros: str
    cons: str
    summary: str
    sentiment_score: float  # -1 to +1


PROMPT_TEMPLATE = (
    "You are a helpful analyst. Given a set of product reviews, produce a concise JSON with keys: "
    "pros (bullet list in one string), cons (bullet list in one string), summary (2-3 sentences), "
    "sentiment_score (float -1..1). Be objective and avoid repetition.\n\n"
    "Reviews:\n{reviews}\n\n"
    "Return ONLY JSON."
)


# Global pipeline instance to avoid reloading the model
_summarization_pipeline = None


def _get_pipeline():
    """Get or create the summarization pipeline."""
    global _summarization_pipeline
    if _summarization_pipeline is None:
        _summarization_pipeline = pipeline(
            "summarization",
            model=settings.hf_model_id,
            torch_dtype="auto",
            device=-1,
            trust_remote_code=True,
        )
    return _summarization_pipeline


def _extract_sentiment_from_text(text: str) -> float:
    """Extract sentiment score from text using simple heuristics."""
    text_lower = text.lower()
    
    # Positive indicators
    positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 
                     'love', 'perfect', 'best', 'outstanding', 'recommend', 'happy',
                     'satisfied', 'pleased', 'impressed', 'quality', 'worth']
    
    # Negative indicators  
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 
                     'disappointed', 'poor', 'waste', 'regret', 'avoid', 'problem',
                     'issue', 'broken', 'defective', 'useless', 'cheap']
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    # Calculate sentiment score (-1 to 1)
    total_words = positive_count + negative_count
    if total_words == 0:
        return 0.0
    
    sentiment_score = (positive_count - negative_count) / max(total_words, 1)
    
    # Normalize to -1 to 1 range
    return max(-1.0, min(1.0, sentiment_score))


def _extract_pros_cons_from_summary(summary: str) -> tuple[str, str]:
    """Extract pros and cons from BART summary using simple parsing."""
    # Look for common patterns in summaries
    pros_patterns = [
        r'pros?:?\s*(.+?)(?=cons?:|$)',
        r'positive:?\s*(.+?)(?=negative:|$)',
        r'good:?\s*(.+?)(?=bad:|$)',
        r'strengths?:?\s*(.+?)(?=weaknesses?:|$)'
    ]
    
    cons_patterns = [
        r'cons?:?\s*(.+?)$',
        r'negative:?\s*(.+?)$',
        r'bad:?\s*(.+?)$',
        r'weaknesses?:?\s*(.+?)$'
    ]
    
    pros = ""
    cons = ""
    
    # Try to extract pros
    for pattern in pros_patterns:
        match = re.search(pattern, summary, re.IGNORECASE | re.DOTALL)
        if match:
            pros = match.group(1).strip()
            break
    
    # Try to extract cons
    for pattern in cons_patterns:
        match = re.search(pattern, summary, re.IGNORECASE | re.DOTALL)
        if match:
            cons = match.group(1).strip()
            break
    
    # If no structured format found, try to split by sentences
    if not pros and not cons:
        sentences = summary.split('.')
        if len(sentences) >= 2:
            pros = sentences[0].strip()
            cons = sentences[1].strip() if len(sentences) > 1 else ""
    
    return pros, cons


def summarize_reviews_async(reviews: list[str]) -> LlamaSummary:
    """Summarize reviews using BART-CNN summarization pipeline."""
    joined = "\n- " + "\n- ".join(r.strip() for r in reviews if r.strip())

    # Use text_summarization for concise 1-2 sentence summary
    pipe = _get_pipeline()
    
    # For large review sets (1000 reviews), generate a more comprehensive summary
    # Adjust based on typical review length:
    # - 10-20 reviews: 50-100 tokens (1-3 sentences)
    # - 100+ reviews: 150-200 tokens (5-10 sentences)
    # - 1000 reviews: 200-300 tokens (comprehensive summary)
    
    num_reviews = len(reviews)
    if num_reviews <= 20:
        max_len = 50
        min_len = 20
    elif num_reviews <= 500:
        max_len = 150
        min_len = 50
    else:  # 100+ reviews
        max_len = 250
        min_len = 100
    
    result = pipe(
        joined,
        max_length=max_len,
        min_length=min_len,
        do_sample=False,
    )

    # Extract the summary text
    summary_text = result[0]["summary_text"]
    
    # Extract sentiment from the original reviews text
    sentiment_score = _extract_sentiment_from_text(joined)
    
    # Try to extract pros and cons from the summary
    pros, cons = _extract_pros_cons_from_summary(summary_text)
    
    # If extraction failed, use the summary as-is
    if not pros and not cons:
        pros = "See summary for details"
        cons = "See summary for details"

    return LlamaSummary(
        pros=pros,
        cons=cons,
        summary=summary_text,
        sentiment_score=sentiment_score,
    )
