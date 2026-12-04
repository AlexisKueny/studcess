import os
import sys

import streamlit as st

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(project_root)

for path in (project_root, os.path.join(project_root, "backend")):
    if path not in sys.path:
        sys.path.insert(0, path)

from app.rag.models import Course
from ui.models import StudyPlan

st.title("Welcome to Studcess")

st.header("Manage your study plans")

if "existing_plans" not in st.session_state:
    st.session_state.existing_plans = [
        StudyPlan(f"Plan {number}", None, [], None, [], "")
        for number in range(1, 4)
    ]

existing_plans: list[StudyPlan] = [
    plan
    if isinstance(plan, StudyPlan)
    else StudyPlan(plan, None, [], None, [], "")
    for plan in st.session_state.existing_plans
]
st.session_state.existing_plans = existing_plans

# Study plan creation form
@st.dialog("Create a new study plan")
def create_study_plan():
    with st.form("create_study_plan_form"):
        plan_name = st.text_input("Study plan name")
        
        # Exam subject selection (pulled from existing in DB)
        subject  = st.selectbox(
            "Select the exam subject",
            # TODO: pull from DB
            ("Mathematics", "Physics", "Chemistry", "Biology", "Computer Science"),
            index=None,
            placeholder="Select a subject",
        )
        
        # Select exam topics the plan would cover
        topics = st.multiselect(
            "Select topics to include in the study plan",
            # TODO: pull from DB
            (
                "Algebra",
                "Calculus",
                "Mechanics",
                "Thermodynamics",
                "Organic Chemistry",
                "Genetics",
                "Algorithms",
            )
        )
        
        # Exam date selection
        exam_date = st.date_input(
            "Select the exam date",
            value=None,
            min_value=None,
            max_value=None,
            key="exam_date"
        )
        
        # Upload extra ressources
        uploaded_files = st.file_uploader(
            "Upload additional resources (optional)",
            accept_multiple_files=True,
            type=["pdf", "docx", "txt"]
        )
        
        # Additional description text field
        description = st.text_area(
            "Additional description (optional)",
            value="",
            placeholder="Enter any additional details about the study plan..."
        )
        
        submitted = st.form_submit_button("Create plan", type="primary")

    if submitted:
        if not plan_name.strip():
            st.error("Enter a name for your study plan.")
        elif subject is None:
            st.error("Select an exam subject.")
        else:
            study_plan = StudyPlan(
                exam_name=plan_name.strip(),
                exam_subject=subject,
                topics=topics,
                exam_date=exam_date,
                uploaded_files=uploaded_files,
                description=description
            )
            existing_plans.append(study_plan)
            st.rerun()

if st.button("Create a new study plan", type="primary"):
    create_study_plan()

topic_badge_colors = ("red", "green", "blue", "orange", "violet", "yellow", "gray")

for index, plan in enumerate(st.session_state.existing_plans.copy()):
    with st.container(border=True):
        st.subheader(plan.exam_name)
        st.write(f"Subject: {plan.exam_subject or 'Not selected'}")
        
        if plan.exam_date is not None:
            st.write(f"Exam date: {plan.exam_date}")
            
        if plan.exam_subject is not None:
            st.write(plan.exam_subject)
            
        if plan.topics:
            with st.container(horizontal=True, gap="small"):
                for topic_index, topic in enumerate(plan.topics):
                    st.badge(
                        topic,
                        color=topic_badge_colors[
                            topic_index % len(topic_badge_colors)
                        ],
                    )
                            
        subject_to_course = {
            "Mathematics": Course.CALCULUS,
            "Computer Science": Course.PROGRAMMING,
        }

        if st.button("Open plan", key=f"open_plan_{index}"):
            st.session_state["selected_study_plan"] = plan
            course = subject_to_course.get(plan.exam_subject or "")

            if course is None:
                st.session_state.pop("chat_course", None)
            else:
                st.session_state["chat_course"] = course

            st.session_state["messages"] = []
            st.switch_page("pages/chat.py")

        if st.button(f"Delete {plan.exam_name}", key=f"delete_plan_{index}"):
            existing_plans.remove(plan)
            st.rerun()