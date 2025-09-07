# frontend/app.py - Streamlit UI
import streamlit as st
import requests
import os
from typing import List, Dict

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Interview Simulator", layout="wide")

st.title("Interview Simulator (Free OSS LLMs)")

if "session" not in st.session_state:
    st.session_state["session"] = None
    st.session_state["current_q"] = 0
    st.session_state["answers"] = {}

with st.form("start"):
    role = st.selectbox("Role", ["Software Engineer", "Product Manager", "Data Analyst"])
    mode = st.selectbox("Mode", ["technical", "behavioral"])
    n_questions = st.slider("Number of questions", min_value=1, max_value=8, value=3)
    submitted = st.form_submit_button("Start Interview")
if submitted:
    payload = {"role": role, "mode": mode, "n_questions": n_questions}
    r = requests.post(f"{API_URL}/create_session", json=payload)
    if r.status_code != 200:
        st.error("Failed to create session: " + r.text)
    else:
        data = r.json()
        st.session_state["session"] = data
        st.session_state["current_q"] = 0
        st.session_state["answers"] = {}

def ask_current_question():
    sess = st.session_state["session"]
    if not sess:
        st.info("Start a session first")
        return
    q = sess["questions"][st.session_state["current_q"]]
    st.subheader(f"Question {st.session_state['current_q']+1}:")
    st.write(q["text"])
    ans = st.text_area("Your answer", key=q["id"], height=200)
    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("Submit Answer", key=f"submit_{q['id']}"):
            resp = requests.post(f"{API_URL}/answer", json={
                "session_id": sess["session_id"],
                "question_id": q["id"],
                "answer_text": ans
            })
            if resp.status_code == 200:
                res = resp.json()
                st.success("Received feedback")
                st.json(res["result"])
                st.session_state["answers"][q["id"]] = {"question": q["text"], "answer": ans, "feedback": res["result"]}
            else:
                st.error("Error: " + resp.text)
    with col2:
        if st.button("Skip", key=f"skip_{q['id']}"):
            st.session_state["current_q"] = min(len(sess["questions"]) - 1, st.session_state["current_q"] + 1)
        if st.button("Retry last submitted", key=f"retry_{q['id']}"):
            # implement retry by calling answer endpoint again with same answer (or you can implement hint mode)
            if q["id"] in st.session_state["answers"]:
                ans_prev = st.session_state["answers"][q["id"]]["answer"]
                resp = requests.post(f"{API_URL}/answer", json={
                    "session_id": sess["session_id"],
                    "question_id": q["id"],
                    "answer_text": ans_prev
                })
                if resp.status_code == 200:
                    st.json(resp.json()["result"])
                else:
                    st.error(resp.text)
    # navigation
    nav_col1, nav_col2 = st.columns([1,1])
    with nav_col1:
        if st.button("Previous") and st.session_state["current_q"] > 0:
            st.session_state["current_q"] -= 1
    with nav_col2:
        if st.button("Next") and st.session_state["current_q"] < len(st.session_state["session"]["questions"]) - 1:
            st.session_state["current_q"] += 1

if st.session_state["session"]:
    ask_current_question()
    st.markdown("---")
    if st.button("Show final summary"):
        sess_id = st.session_state["session"]["session_id"]
        r = requests.get(f"{API_URL}/summary/{sess_id}")
        if r.status_code == 200:
            st.json(r.json())
            # download data
            import json, io
            dump = {"session": st.session_state["session"], "answers": st.session_state["answers"], "summary": r.json()}
            st.download_button("Download session JSON", data=json.dumps(dump, indent=2), file_name=f"session_{sess_id}.json")
        else:
            st.error("Failed to get summary: " + r.text)
