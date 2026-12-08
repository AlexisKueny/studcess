"""
Interface for fetching and storing study plans from the Supabase database
"""
from typing import Any, cast

import streamlit as st
from postgrest.exceptions import APIError

from app.rag.models import Language
from config import supabase_client
from ui.models import StudyPlan

from pydantic import TypeAdapter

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
    
def get_generated(plan_id: str, topic: str, language: Language, schema):
    res = (
        supabase_client.table("generated_content")
        .select("content")
        .eq("plan_id",plan_id)
        .eq("topic",topic)
        .eq("language",language.value)
        .eq("schema_name",schema.__name__)
        .limit(1)
        .execute()
    )
    
    rows = cast(list[dict[str,Any]], res.data)
    
    if not rows:
        return None
    
    return TypeAdapter(schema).validate_python(rows[0]["content"])

def save_generated(plan_id:str, topic:str, language:Language, schema, content) -> None:
    supabase_client.table("generated_content").upsert({
        "plan_id": plan_id,
        "topic": topic,
        "language": language.value,
        "schema_name": schema.__name__,
        "content": TypeAdapter(schema).dump_python(content,mode="json")
    }).execute()