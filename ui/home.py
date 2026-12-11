"""
The home page of the Studcess app, where users can create and manage their study plans.
"""
import streamlit as st
from postgrest.exceptions import APIError

from rag.models import ContentType, Course, Language
from rag.pipeline import ingest_uploads
from ui.models import StudyPlan
from ui.plans_repository import create_plan, delete_plan, get_course_topics, get_plans

from postgrest.exceptions import APIError

MAX_TOPICS = 20

st.title("Welcome to Studcess")

st.header("Manage your study plans")

existing_plans: list[StudyPlan] = get_plans()

# ------------------ Study plan creation form --------------------------
@st.dialog("Create a new study plan")
def create_study_plan():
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
    suggested_topics = get_course_topics(subject.value) if subject else []   
    
    # Form for filling out information about the study plan
    if subject: 
        with st.form("create_study_plan_form"):
            plan_name = st.text_input("Study plan name")
            
            topics = st.multiselect(
                "Topics to include in the study plan",
                suggested_topics,  # can be an empty list for now
                accept_new_options=False,
                max_selections=MAX_TOPICS,
                placeholder="Pick topics",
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
            with(st.expander("Upload additional documents")):
                upload_content_type = st.selectbox(
                    "Type of uploaded resources",
                    list(ContentType),
                    format_func=lambda ct: ct.value.title(),
                )

                upload_language = st.selectbox(
                    "Language of uploaded resources",
                    list(Language),
                    format_func=lambda lang: lang.name.title(),
                )
                
                
                uploaded_files = st.file_uploader(
                    "Upload files",
                    accept_multiple_files=True,
                    type=["pdf", "docx", "md"]
                )
        
            submitted = st.form_submit_button("Create plan", type="primary")

            # Validation checks
            if submitted:        
                if not plan_name.strip():
                    st.error("Enter a name for your study plan.")
                elif any(p.exam_name == plan_name.strip() for p in existing_plans):
                    st.error("A study plan with this name already exists.")
                elif subject is None:
                    st.error("Select an exam subject.")
                else:
                    if uploaded_files:
                        try:
                            with st.spinner("Processing your files..."):
                                ingest_uploads(uploaded_files, subject, upload_language, upload_content_type)
                        except Exception as e:
                            st.error(f"Could not process the uploaded files: {e}")
                            st.stop()
                        get_course_topics.clear()
                    
                    plan = StudyPlan(
                        exam_name=plan_name.strip(),
                        course=subject,
                        topics=topics,
                        exam_date=exam_date,
                        uploaded_files=uploaded_files,
                        description="",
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
            st.switch_page("study_plan/chat.py")
            
        if st.button(f"Delete {plan.exam_name}", key=f"delete_plan_{plan.id}"):
            delete_plan(plan.id)
            st.session_state.get("chats", {}).pop(plan.id, None)
            st.rerun()