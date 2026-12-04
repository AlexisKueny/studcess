import os
import sys

import streamlit as st

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(project_root)

for path in (project_root, os.path.join(project_root, "backend")):
    if path not in sys.path:
        sys.path.insert(0, path)

st.set_page_config(page_title="Studcess", page_icon="🧑‍🎓")

# ---------------------------------------------------  Navigation ---------------------------------------------------
home = st.Page("home.py", title="Home", icon=":material/home:", default=True)
chat = st.Page("pages/chat.py", title="Chat", icon="💬")
study = st.Page("pages/study.py", title="Study", icon="📖")

pg = st.navigation([home, chat, study], position="hidden")

# Going home closes the open plan
if pg.url_path == home.url_path:
    st.session_state.pop("selected_study_plan", None)

with st.sidebar:
    st.page_link(home)

    if plan := st.session_state.get("selected_study_plan"):
        st.subheader(plan.exam_name)
        st.page_link(chat)
        st.page_link(study)

pg.run()