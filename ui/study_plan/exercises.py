import streamlit as st

from app.rag.models import Language, MCQBatch, OpenQuestionBatch
from ui.study_plan.generated_content import get_content
from ui.models import StudyPlan

plan: StudyPlan | None = st.session_state.get("selected_study_plan")
topic: str | None = st.session_state.get("selected_topic")

if plan is None or topic is None:
    st.switch_page("study_plan/study.py")
    st.stop()
    
st.page_link("study_plan/study.py", label="Back to study plan", icon=":material/arrow_back:")

st.title(topic)

with st.sidebar:
    language = st.selectbox("Language", list(Language), format_func=lambda l: l.name.title())

st.header("Multiple choise questions")

batch = get_content(MCQBatch, plan, topic, language)
if batch:
    for i, q in enumerate(batch.questions):
        st.subheader(f"Question {i + 1}")
        choice = st.radio(q.question, q.options, index=None, key=f"mcq_{i}")
        if choice is not None:
            if choice == q.answer:
                st.success("Correct!")
            else:
                st.error(f"Wrong, the answer was: {q.answer}")
            st.caption(q.explanation)

st.header("Open ended exercises")

batch = get_content(OpenQuestionBatch, plan, topic, language)
if batch:
    for i, q in enumerate(batch.questions):
        st.subheader(f"Question {i + 1}")
        st.markdown(q.question)
        st.text_area("Your answer", key=f"open_{i}")
        with st.expander("Show answer"):
            st.markdown(q.answer)
            st.caption(q.explanation)