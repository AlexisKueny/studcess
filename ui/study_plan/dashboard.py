import pandas as pd
import streamlit as st

from rag.models import MCQBatch, MockExam, OpenQuestionBatch, TrueFalseBatch
from ui.models import StudyPlan
from ui.plans_repository import get_attempts

plan: StudyPlan | None = st.session_state.get("selected_study_plan")
if plan is None:
    st.switch_page("home.py")
    st.stop()

st.title(f"{plan.exam_name} progress")

if not plan.topics:
    st.info("This plan has no topics")
    st.stop()

questions_per_topic = MCQBatch.batch_size + OpenQuestionBatch.batch_size + TrueFalseBatch.batch_size
attempts = pd.DataFrame(get_attempts(plan.id), columns=["topic", "schema_name", "correct"])
is_exam = attempts["schema_name"] == MockExam.__name__
practice = attempts[~is_exam]
exam_attempts = attempts[is_exam]

stats = (
    practice.groupby("topic")["correct"]
    .agg(answered="count", correct="sum")
    .reindex(plan.topics, fill_value=0)
)

stats["accuracy"] = stats["correct"] / stats["answered"].where(stats["answered"] > 0)
completed = int((stats["answered"] >= questions_per_topic).sum())

st.header("Completion")
st.metric("Topics completed", f"{completed} / {len(plan.topics)}")
st.progress(completed / len(plan.topics))

st.header("Accuracy per topic")
practiced = stats[stats["answered"] > 0]

if practiced.empty:
    st.caption("No answers yet.")
else:
    st.bar_chart(practiced["accuracy"] * 100, horizontal=True, x_label="Accuracy (%)", y_label="",color="green")

st.header("Mock exam")
if exam_attempts.empty:
    st.caption("No mock exam answers yet.")
else:
    st.metric(
        "Mock exam accuracy",
        f"{exam_attempts['correct'].mean():.0%}",
        help=f"{int(exam_attempts['correct'].sum())} / {len(exam_attempts)} answers correct",
    )