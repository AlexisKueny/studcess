import streamlit as st

from app.rag.models import Language, TheoryPage
from ui.study_plan.generated_content import get_content
from ui.models import StudyPlan

plan: StudyPlan | None = st.session_state.get("selected_study_plan")
topic: str | None = st.session_state.get("selected_topic")

if plan is None or topic is None:
    st.switch_page("study_plan/study.py")
    st.stop()
    
st.page_link("study_plan/study.py", label="Back to study plan", icon=":material/arrow_back:")

with st.sidebar:
    language = st.selectbox("Language", list(Language), format_func=lambda l: l.name.title())

page = get_content(TheoryPage, plan, topic, language)
if page:
    st.title(page.title)
    for s in page.sections:
        st.header(s.title)
        st.markdown(s.content)