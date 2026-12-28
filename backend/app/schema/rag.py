from typing import List, Optional
from pydantic import BaseModel, Field


class RAGQueryRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=6000,
        description="Natural language question about personal competitive programming submissions.",
    )
    previous: str = Field(default="", max_length=1600)
    top_k: Optional[int] = Field(
        default=5,
        description="Maximum number of unique submission context sources to retrieve.",
    )


class RAGSourceCitation(BaseModel):
    submission_id: str
    problem_id: str
    problem_title: str
    platform: str
    language: str
    has_source_code: bool
    similarity_score: float
    verdict: str = ""
    excerpt: str = ""
    stamp: str = ""
    failed_case: Optional[dict] = None


class RAGQueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[RAGSourceCitation]
    retrieval_count: int
    has_relevant_context: bool
    intent_category: Optional[str] = None
    analytics_summary: Optional[dict] = None

    local_review: bool = False
    matched: int = 0
    accepted: int = 0
    lesson: Optional[dict] = None
    practice: List[dict] = Field(default_factory=list)
