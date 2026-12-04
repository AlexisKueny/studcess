import streamlit as st

from ui.models import StudyPlan

# Only reachable with an open plan
plan: StudyPlan | None = st.session_state.get("selected_study_plan")
if plan is None:
    st.switch_page("home.py")
    st.stop()

st.title("Hello world")

# TODO: Populate this page with the generated content from study plan:
# For each day per day in between current day and exam date:
#     - Theory page for topic covered that day
#     - Practice questions page for topic covered that day
# Last day before exam make the mock exam page accessible.