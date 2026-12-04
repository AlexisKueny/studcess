"""
The chat interface, where users can ask direct questions about their course material
"""
import logging

import streamlit as st

from app.rag.models import ContentType, Language
from app.rag.pipeline import answer_question
from ui.models import StudyPlan

logger = logging.getLogger(__name__)

# Only reachable with an open plan
plan: StudyPlan | None = st.session_state.get("selected_study_plan")
if plan is None:
    st.switch_page("home.py")
    st.stop()

# Each plan keeps its own history
chats: dict[str, list[dict]] = st.session_state.setdefault("chats", {})
messages = chats.setdefault(plan.id, [])

with st.sidebar:
    st.header("Chat settings")
    st.caption(f"Subject: {plan.course.value.title()}")
    if plan.exam_date:
        st.caption(f"Exam: {plan.exam_date}")

    content_type = st.selectbox("Content Type", list(ContentType))
    language = st.selectbox("Language", list(Language))

    if st.button("Clear chat"):
        messages.clear()
        st.rerun()

st.title(plan.exam_name)

for m in messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input(f"Ask about {plan.exam_name}"):
    messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the course material..."):
                result = answer_question(
                    prompt, plan.course, content_type, language
                )
        except Exception:
            logger.exception("answer_question failed")
            st.error("An error occurred while processing your request.")
            st.stop()

        st.markdown(result.answer)

    messages.append({"role": "assistant", "content": result.answer})