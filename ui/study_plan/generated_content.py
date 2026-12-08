import streamlit as st

from app.rag.models import Language
from app.rag.pipeline import generate_study_content
from ui.models import StudyPlan
from ui.plans_repository import get_generated, save_generated

def get_content(schema,plan: StudyPlan, topic: str, language: Language):
    generated: dict = st.session_state.setdefault("generated_content", {})
    key = (plan.id, topic, language, schema.__name__)
    
    if key not in generated:
        stored = get_generated(plan.id, topic, language, schema)
        
        # Load from DB if it exists
        if stored is not None:
            generated[key] = stored
        else:
            # Generate new content if its new
            exam_description = f"{plan.exam_name}, {plan.description}".strip()
            
            with st.spinner("Generating content"):
                try:
                    generated[key] = generate_study_content(schema, topic, plan.course, language, exam_description)
                except Exception as e:
                    print("Error generating content",e)
                    st.error("An error occured generating the content.")
                    st.stop()
            
            # Store generated content into the database
            if generated[key] is not None:
                save_generated(plan.id, topic, language, schema, generated[key])
    
    if generated[key] is None:
        st.info("This topic isnt covered in the course material")
    
    return generated[key]

