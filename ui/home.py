"""
The home page of the Studcess app, where users can create and manage their study plans.
"""
import streamlit as st
from postgrest.exceptions import APIError

from app.rag.models import Course
from ui.models import StudyPlan
from ui.plans_repository import create_plan, delete_plan, get_plans

from postgrest.exceptions import APIError

MAX_TOPICS = 20
MAX_TOPIC_LENGTH = 20

# Helpers
def clean_topic_names(topics: list[str]) -> list[str]:
    cleaned = []

    for t in topics:
        t = " ".join(t.split()).lower()
        if t:
            cleaned.append(t)

    return list(set(cleaned))


st.title("Welcome to Studcess")

st.header("Manage your study plans")

existing_plans: list[StudyPlan] = get_plans()

# ------------------ Study plan creation form --------------------------
@st.dialog("Create a new study plan")
def create_study_plan():
    with st.form("create_study_plan_form"):
        plan_name = st.text_input("Study plan name")
        
        # Exam subject selection (pulled from existing in DB)
        subject  = st.selectbox(
            "Select the exam subject",
            # TODO: pull from DB
            list(Course),
            format_func=lambda course: course.value.title(),
            index=None,
            placeholder="Select a subject",
        )
        
        # Select exam topics the plan would cover
        suggested_topics = [] 
        
        topics = st.multiselect(
            "Topics to include in the study plan",
            suggested_topics,  # can be an empty list for now
            accept_new_options=True,
            max_selections=MAX_TOPICS,
            placeholder="Pick or type a topic and press enter",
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
        names = clean_topic_names(topics)
        too_long = [n for n in names if len(n) > MAX_TOPIC_LENGTH]        
        
        if not plan_name.strip():
            st.error("Enter a name for your study plan.")
        elif any(p.exam_name == plan_name.strip() for p in existing_plans):
            st.error("A study plan with this name already exists.")
        elif subject is None:
            st.error("Select an exam subject.")
        elif too_long:
            st.error(f"Topics must be at most {MAX_TOPIC_LENGTH} characters: {too_long}")
        else:
            plan = StudyPlan(
                exam_name=plan_name.strip(),
                course=subject,
                topics=names,
                exam_date=exam_date,
                uploaded_files=uploaded_files,
                description=description.strip(),
            )
            
            try:
                create_plan(plan)
            except APIError as e:
                if e.code == "23505":
                    st.error("A study plan with this name already exists.")
                else:
                    raise
            else:
                st.rerun()

if st.button("Create a new study plan", type="primary"):
    create_study_plan()

# ------------------ Display existing study plans --------------------------
topic_badge_colors = ("red", "green", "blue", "orange", "violet", "yellow")

for plan in existing_plans:
    with st.container(border=True):
        st.subheader(plan.exam_name)
        st.write(f"Subject: {plan.course.value.title()}")

        if plan.exam_date is not None:
            st.write(f"Exam date: {plan.exam_date}")

        if plan.topics:
            with st.container(horizontal=True, gap="small"):
                for topic_index, topic in enumerate(plan.topics):
                    st.badge(
                        topic,
                        color=topic_badge_colors[topic_index % len(topic_badge_colors)],
                    )

        if st.button("Open plan", key=f"open_plan_{plan.id}"):
            st.session_state["selected_study_plan"] = plan
            st.switch_page("pages/chat.py")
            
        if st.button(f"Delete {plan.exam_name}", key=f"delete_plan_{plan.id}"):
            delete_plan(plan.id)
            st.session_state.get("chats", {}).pop(plan.id, None)
            st.rerun()