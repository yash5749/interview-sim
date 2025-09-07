# backend/db.py - simple JSON store (thread safe single-process)
import json
import os
from typing import Dict, Any, Optional
from threading import Lock
from pathlib import Path
from .models import Session, gen_id, Question, SavedAnswer
from pydantic import parse_obj_as

DATA_FILE = Path(__file__).parent / "sessions.json"
_lock = Lock()

def _read_store() -> Dict[str, Any]:
    if not DATA_FILE.exists():
        return {}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def _write_store(data: Dict[str, Any]) -> None:
    tmp = DATA_FILE.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, default=str, indent=2)
    tmp.replace(DATA_FILE)

def create_session(payload: Dict[str, Any]) -> Session:
    with _lock:
        store = _read_store()
        sid = gen_id("sess")
        session = Session(
            session_id=sid,
            role=payload["role"],
            mode=payload["mode"],
            domain=payload.get("domain"),
            questions=payload["questions"],
        )
        store[sid] = session.dict()
        _write_store(store)
        return session

def save_answer(session_id: str, saved_answer: Dict[str, Any]) -> None:
    with _lock:
        store = _read_store()
        if session_id not in store:
            raise KeyError("session not found")
        store[session_id].setdefault("answers", []).append(saved_answer)
        _write_store(store)

def get_session(session_id: str) -> Optional[Session]:
    store = _read_store()
    if session_id not in store:
        return None
    return parse_obj_as(Session, store[session_id])

def list_sessions() -> Dict[str, Any]:
    return _read_store()
