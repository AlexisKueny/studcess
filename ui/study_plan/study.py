import streamlit as st

from ui.models import StudyPlan

# Only reachable with an open plan
plan: StudyPlan | None = st.session_state.get("selected_study_plan")
if plan is None:
    st.switch_page("home.py")
    st.stop()

st.title(plan.exam_name)

# TODO: If no specific topics have been selected use all the topics available
if not plan.topics:
    st.info("This plan has no topics")
    st.stop()

for i,topic in enumerate(plan.topics):
    st.header(topic)

    for label in ("Theory","Exercises"):
        with st.container(border=True):
            st.subheader(label)
            
            if st.button(f"Open {label.lower()}", key=f"open_{label}_{i}"):
                st.session_state["selected_topic"] = topic
                st.switch_page(f"study_plan/{label.lower()}.py")

# TODO: Populate this page with the generated content from study plan:
# For each day per day in between current day and exam date:
#     - Theory page for topic covered that day
#     - Practice questions page for topic covered that day
# Last day before exam make the mock exam page accessible.