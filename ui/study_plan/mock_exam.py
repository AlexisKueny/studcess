import streamlit as st

from rag.models import MCQ, Language, MockExam, TrueFalseBatch
from ui.study_plan.generated_content import get_content
from ui.models import StudyPlan
from ui.plans_repository import record_attempt

def record_exam(plan_id: str, topic: str, index: int, key: str, expected) -> None:
    record_attempt(plan_id, topic, MockExam, index, st.session_state[key] == expected)

plan: StudyPlan | None = st.session_state.get("selected_study_plan")

if plan is None or not plan.topics:
    st.switch_page("study_plan/study.py")
    st.stop()

st.page_link("study_plan/study.py", label="Back to study plan", icon=":material/arrow_back:")

with st.sidebar:
    language = st.selectbox("Language", list(Language), format_func=lambda l: l.name.title())

exam = get_content(
    MockExam, plan, plan.topics, language,
    not_covered="Mock exam generation is not available: no past exam covers the topics of this plan."
)

if exam:
    exam_topic = ", ".join(plan.topics)

    st.title(exam.title)

    if exam.duration_minutes:
        st.caption(f"Duration: {exam.duration_minutes} minutes")
    st.markdown(exam.instructions)
    
    i = 0
    for q in exam.questions:
        st.subheader(f"{q.title} ({q.points:g} pts)" if q.points else q.title)

        if isinstance(q.content, MCQ):
            key = f"exam_{i}"
            choice = st.radio(
                q.content.question, q.content.options, index=None, key=key,
                on_change=record_exam, args=(plan.id, exam_topic, i, key, q.content.answer),
            )
            if choice is not None:
                if choice == q.content.answer:
                    st.success("Correct!")
                else:
                    st.error(f"Wrong, the answer was: {q.content.answer}")
                st.caption(q.content.explanation)
            i += 1

        elif isinstance(q.content, TrueFalseBatch):
            for s in q.content.questions:
                key = f"exam_{i}"
                choice = st.radio(
                    s.statement, [True, False], index=None, horizontal=True,
                    format_func=lambda b: "True" if b else "False", key=key,
                    on_change=record_exam, args=(plan.id, exam_topic, i, key, s.answer),
                )
                if choice is not None:
                    if choice == s.answer:
                        st.success("Correct!")
                    else:
                        st.error(f"Wrong, the statement is {'true' if s.answer else 'false'}")
                    st.caption(s.explanation)
                i += 1

        else:
            key = f"exam_{i}"
            st.markdown(q.content.question)
            st.text_area("Your answer", key=key)
            with st.expander("Show solution"):
                st.markdown(q.content.answer)
                st.caption(q.content.explanation)
                st.caption("Did you get it right?")
                st.feedback(
                    "thumbs", key=f"{key}_eval",
                    on_change=record_exam, args=(plan.id, exam_topic, i, f"{key}_eval", 1),
                )
            i += 1