import streamlit as st

from rag.models import Language, MCQBatch, OpenQuestionBatch, TrueFalseBatch
from ui.study_plan.generated_content import get_content
from ui.models import StudyPlan

from ui.plans_repository import record_attempt

# Record attempts for the dashboard
def record_mcq(plan_id: str, topic: str, index: int, answer: str) -> None:
    record_attempt(
        plan_id,
        topic,
        MCQBatch,
        index,
        st.session_state[f"mcq_{index}"] == answer
    )

def record_open(plan_id: str, topic: str, index: int) -> None:
    record_attempt(
        plan_id,
        topic,
        OpenQuestionBatch,
        index,
        st.session_state[f"oq_{index}"] == 1
    )

def record_tf(plan_id: str, topic: str, index: int, answer: bool) -> None:
    record_attempt(
        plan_id,
        topic,
        TrueFalseBatch,
        index,
        st.session_state[f"tf_{index}"] == answer
    )

plan: StudyPlan | None = st.session_state.get("selected_study_plan")
topic: str | None = st.session_state.get("selected_topic")

if plan is None or topic is None:
    st.switch_page("study_plan/study.py")
    st.stop()
    
st.page_link("study_plan/study.py", label="Back to study plan", icon=":material/arrow_back:")

st.title(topic)

with st.sidebar:
    language = st.selectbox("Language", list(Language), format_func=lambda l: l.name.title())

st.header("True or false")

batch = get_content(TrueFalseBatch, plan, [topic], language)
if batch:
    for i, q in enumerate(batch.questions):
        st.subheader(f"Statement {i + 1}")
        choice = st.radio(
            q.statement, [True, False], index=None, horizontal=True,
            format_func=lambda b: "True" if b else "False", key=f"tf_{i}",
            on_change=record_tf, args=(plan.id, topic, i, q.answer),
        )
        if choice is not None:
            if choice == q.answer:
                st.success("Correct!")
            else:
                st.error(f"Wrong, the statement is {'true' if q.answer else 'false'}")
            st.caption(q.explanation)

st.header("Multiple choise questions")

batch = get_content(MCQBatch, plan, [topic], language)
if batch:
    for i, q in enumerate(batch.questions):
        st.subheader(f"Question {i + 1}")
        choice = st.radio(
            q.question, q.options, index=None, key=f"mcq_{i}",
            on_change=record_mcq, args= (plan.id,topic,i,q.answer),
        )
        if choice is not None:
            if choice == q.answer:
                st.success("Correct!")
            else:
                st.error(f"Wrong, the answer was: {q.answer}")
            st.caption(q.explanation)

st.header("Open ended exercises")

batch = get_content(OpenQuestionBatch, plan, [topic], language)
if batch:
    for i, q in enumerate(batch.questions):
        st.subheader(f"Question {i + 1}")
        st.markdown(q.question)
        st.text_area("Your answer", key=f"open_{i}")
        
        with st.expander("Show answer"):
            st.markdown(q.answer)
            st.caption(q.explanation)
            st.subheader("Did you get it right?")
            st.feedback(
                "thumbs", key=f"oq_{i}",
                on_change=record_open, args=(plan.id,topic,i)
            )