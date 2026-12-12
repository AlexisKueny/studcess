import os
import sys

import streamlit as st

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(project_root)

for path in (project_root, os.path.join(project_root, "backend")):
    if path not in sys.path:
        sys.path.insert(0, path)

from ui.auth import logout_button, require_login

st.set_page_config(page_title="Studcess", page_icon="🧑‍🎓")

require_login()

# ---------------------------------------------------  Navigation ---------------------------------------------------
home = st.Page("home.py", title="Home", icon=":material/home:", default=True)
chat = st.Page("study_plan/chat.py", title="Chat", icon="💬")
study = st.Page("study_plan/study.py", title="Study", icon="📖")
theory = st.Page("study_plan/theory.py", title="Theory", icon="📄")
exercises = st.Page("study_plan/exercises.py", title="Exercises", icon="📝")
profile = st.Page("profile.py", title="Profile",icon=":material/person:")
mock_exam = st.Page("study_plan/mock_exam.py", title="Mock exam", icon="🎓")
dashboard = st.Page("study_plan/dashboard.py", title="Dashboard", icon="📊")

pg = st.navigation([home, chat, study, theory, exercises, mock_exam,dashboard, profile], position="hidden")

# Going home closes the open plan
if pg.url_path == home.url_path:
    st.session_state.pop("selected_study_plan", None)

with st.sidebar:
    st.page_link(home)
    st.page_link(profile)

    if plan := st.session_state.get("selected_study_plan"):
        st.header(plan.exam_name)
        st.page_link(chat)
        st.page_link(study)
        st.page_link(dashboard)
    
    logout_button()

pg.run()