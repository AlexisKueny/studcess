import streamlit as st

from rag.models import MCQ, Language, MockExam, TrueFalse
from ui.study_plan.generated_content import get_content
from ui.models import StudyPlan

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
    st.title(exam.title)
    
    if exam.duration_minutes:
        st.caption(f"Duration: {exam.duration_minutes} minutes")
    st.markdown(exam.instructions)
    
    for i, q in enumerate(exam.questions):
        st.subheader(f"{q.title} ({q.points} pts)" if q.points else q.title)

        if isinstance(q.content, MCQ):
            choice = st.radio(q.content.question, q.content.options, index=None, key=f"exam_{i}")
            if choice is not None:
                if choice == q.content.answer:
                    st.success("Correct!")
                else:
                    st.error(f"Wrong, the answer was: {q.content.answer}")
                st.caption(q.content.explanation)
                
        elif isinstance(q.content, TrueFalse):
            st.markdown(q.content.instructions)
            for j, s in enumerate(q.content.statements):
                choice = st.radio(
                    s.statement, [True, False], index=None, horizontal=True,
                    format_func=lambda b: "True" if b else "False", key=f"exam_{i}_{j}",
                )
                if choice is not None:
                    if choice == s.answer:
                        st.success("Correct!")
                    else:
                        st.error("Wrong")
                    st.caption(s.explanation)
        else:
            st.markdown(q.content.question)
            st.text_area("Your answer", key=f"exam_{i}")
            with st.expander("Show solution"):
                st.markdown(q.content.answer)
                st.caption(q.content.explanation)