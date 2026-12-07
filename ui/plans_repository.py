"""
Interface for fetching and storing study plans from the Supabase database
"""
from typing import Any, cast

import streamlit as st
from postgrest.exceptions import APIError

from config import supabase_client
from ui.models import StudyPlan

@st.cache_data(ttl=60)
def get_plans() -> list[StudyPlan]:
    response = (
        supabase_client.table("study_plans")
        .select("*, study_plan_topics(name)")
        .order("created_at")
        .execute()
    )
    
    rows = cast(list[dict[str, Any]], response.data)
    return [StudyPlan.from_row(row) for row in rows]

@st.cache_data(ttl=300)
def get_course_topics(course: str) -> list[str]:
    res = (
        supabase_client.table("course_topics_view")
        .select("topic")
        .eq("course", course)
        .execute()
    )
    
    rows = cast(list[dict[str, Any]], res.data)
    return [r["topic"] for r in rows if r["topic"]]

def create_plan(plan: StudyPlan) -> None:
    supabase_client.table("study_plans").insert(plan.row).execute()
    if plan.topic_rows:
        try:
            supabase_client.table("study_plan_topics").insert(plan.topic_rows).execute()
        except APIError:
            supabase_client.table("study_plans").delete().eq("id", plan.id).execute()
            raise
    get_plans.clear()

def delete_plan(plan_id: str) -> None:
    supabase_client.table("study_plans").delete().eq("id", plan_id).execute()
    get_plans.clear()