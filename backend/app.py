# backend/app.py
from dotenv import load_dotenv
load_dotenv()
import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import CreateSessionReq, CreateSessionResp, AnswerReq, EvalResult, Question
from .db import create_session, save_answer, get_session
from .llm import evaluate_answer, pick_questions
from pydantic import parse_obj_as
from typing import Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend")

app = FastAPI(title="Interview Simulator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.post("/create_session", response_model=CreateSessionResp)
def create_session_endpoint(req: CreateSessionReq):
    # pick questions
    qs = pick_questions(req.role, req.mode, req.domain, req.n_questions)
    questions = [Question(**q) for q in qs]
    session_obj = create_session({
        "role": req.role,
        "mode": req.mode,
        "domain": req.domain,
        "questions": [q.dict() for q in questions],
    })
    return CreateSessionResp(session_id=session_obj.session_id, questions=questions)

@app.post("/answer")
def answer_endpoint(req: AnswerReq):
    session = get_session(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="session not found")
    # find question text
    q_text = next((q.text for q in session.questions if q.id == req.question_id), None)
    if not q_text:
        raise HTTPException(status_code=404, detail="question not part of session")
    # call LLM
    try:
        result = evaluate_answer(q_text, req.answer_text, session.role, session.mode)
    except Exception as exc:
        logger.exception("LLM evaluation failed")
        raise HTTPException(status_code=500, detail=str(exc))
    # construct saved answer
    from .models import EvalResult as ER, SavedAnswer
    er = ER(**{
        "clarity": result.get("clarity", 0),
        "correctness": result.get("correctness", 0),
        "completeness": result.get("completeness", 0),
        "overall": result.get("overall", 0),
        "feedback": result.get("feedback", ""),
        "improvements": result.get("improvements", ""),
        "resources": result.get("resources", []),
        "raw_llm": result.get("raw_llm")
    })
    saved = SavedAnswer(question_id=req.question_id, answer_text=req.answer_text, result=er)
    # save
    save_answer(req.session_id, saved.dict())
    return {"status": "ok", "result": er.dict()}

@app.get("/summary/{session_id}")
def summary(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")
    # aggregate
    answers = session.answers or []
    if not answers:
        return {"session_id": session_id, "summary": "no answers yet"}
    clarity = sum(a["result"]["clarity"] for a in answers) / len(answers)
    correctness = sum(a["result"]["correctness"] for a in answers) / len(answers)
    completeness = sum(a["result"]["completeness"] for a in answers) / len(answers)
    overall = sum(a["result"]["overall"] for a in answers) / len(answers)
    strengths = []
    improvements = []
    for a in answers:
        feedback = a["result"].get("feedback","")
        if "good" in feedback.lower() or "well" in feedback.lower():
            strengths.append(a["question_id"])
        improvements.append(a["result"].get("improvements",""))
    return {
        "session_id": session_id,
        "aggregate": {
            "clarity": clarity,
            "correctness": correctness,
            "completeness": completeness,
            "overall": overall
        },
        "strengths": strengths,
        "improvement_suggestions": improvements
    }
