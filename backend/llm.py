# backend/llm.py  — OLLAMA-ONLY, no HF/torch fallback
import os, json, re, logging, requests
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

SCORE_PROMPT = """
You are an evaluator. Score the candidate's answer.

Return a JSON with keys:
{{ 
  "clarity": (0-10), 
  "correctness": (0-10), 
  "completeness": (0-10), 
  "overall": (0-10),
  "feedback": "string",
  "improvements": "string",
  "resources": ["string", ...]
}}

Question: {question}
Answer: {answer}
Role: {role}
Mode: {mode}

JSON:
"""


def _extract_json(text: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(text)
    except Exception:
        m = re.search(r'\{.*\}', text, re.DOTALL)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
        return None

def _call_ollama(prompt: str, model: str = OLLAMA_MODEL, timeout: int = 120) -> str:
    url = f"{OLLAMA_API_URL}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2}
    }
    r = requests.post(url, json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    # Ollama returns {"response": "..."}
    resp_text = data.get("response", "")
    if not resp_text:
        raise RuntimeError("Empty response from Ollama")
    return resp_text

def evaluate_answer(question: str, answer: str, role: str, mode: str) -> Dict[str, Any]:
    SCORE_PROMPT = """
You are an evaluator. Score the candidate's answer.

Return a JSON with keys:
{{ 
  "clarity": (0-10), 
  "correctness": (0-10), 
  "completeness": (0-10), 
  "overall": (0-10),
  "feedback": "string",
  "improvements": "string",
  "resources": ["string", ...]
}}

Question: {question}
Answer: {answer}
Role: {role}
Mode: {mode}

JSON:
"""

    prompt = SCORE_PROMPT.format(question=question, answer=answer, role=role, mode=mode)
    raw = _call_ollama(prompt)

    print("RAW OLLAMA RESPONSE:", raw)   # 👈 Debug line add karo

    parsed = _extract_json(raw)

    if not parsed:
        return {
            "clarity": 0, "correctness": 0, "completeness": 0, "overall": 0,
            "feedback": "Model did not return valid JSON. Try again.",
            "improvements": "Answer with structure and real examples.",
            "resources": [],
            "raw_llm": raw
        }
    safe = {
        "clarity": int(parsed.get("clarity", 0) or 0),
        "correctness": int(parsed.get("correctness", 0) or 0),
        "completeness": int(parsed.get("completeness", 0) or 0),
        "overall": int(parsed.get("overall", 0) or 0),
        "feedback": parsed.get("feedback", ""),
        "improvements": parsed.get("improvements", ""),
        "resources": parsed.get("resources", []),
        "raw_llm": raw
    }

    return safe
    # sanitize ints
    for k in ("clarity","correctness","completeness","overall"):
        try:
            parsed[k] = int(parsed[k])
        except Exception:
            parsed[k] = 0
    parsed.setdefault("feedback","")
    parsed.setdefault("improvements","")
    parsed.setdefault("resources",[])
    parsed["raw_llm"] = raw
    return parsed

def pick_questions(role: str, mode: str, domain: Optional[str], n: int, bank_path: Optional[str] = None):
    if bank_path is None:
        bank_path = Path(__file__).parent / "question_bank.json"
    with open(bank_path, "r", encoding="utf-8") as f:
        bank = json.load(f)
    key = role.lower().replace(" ", "_")
    results = bank.get(key, {}).get(mode, [])
    return results[:n]
