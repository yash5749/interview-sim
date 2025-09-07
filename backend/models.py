# backend/models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import uuid4


def gen_id(prefix: str = "sess") -> str:
    return f"{prefix}-{uuid4().hex[:8]}"


class CreateSessionReq(BaseModel):
    role: str
    domain: Optional[str] = None
    mode: str  # "technical" or "behavioral"
    n_questions: int = Field(default=4, ge=1, le=20)


class Question(BaseModel):
    id: str
    text: str


class CreateSessionResp(BaseModel):
    session_id: str
    questions: List[Question]


class AnswerReq(BaseModel):
    session_id: str
    question_id: str
    answer_text: str


class EvalResult(BaseModel):
    clarity: int
    correctness: int
    completeness: int
    overall: int
    feedback: str
    improvements: str
    resources: List[str]
    raw_llm: Optional[str] = None


class SavedAnswer(BaseModel):
    question_id: str
    answer_text: str
    result: EvalResult
    ts: datetime = Field(default_factory=datetime.utcnow)


class Session(BaseModel):
    session_id: str
    role: str
    mode: str
    domain: Optional[str]
    questions: List[Question]
    answers: List[SavedAnswer] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
