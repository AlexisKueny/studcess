import streamlit as st

from rag.models import Language
from rag.pipeline import generate_study_content
from ui.models import StudyPlan
from ui.plans_repository import get_generated, save_generated

def get_content(schema,plan: StudyPlan, topics: list[str], language: Language, not_covered: str = "This topic isnt covered in the course material"):
    generated: dict = st.session_state.setdefault("generated_content", {})
    topic = ", ".join(topics)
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
                    generated[key] = generate_study_content(schema, topics, plan.course, language, exam_description)
                except Exception as e:
                    print("Error generating content",e)
                    st.error("An error occured generating the content.")
                    st.stop()
            
            # Store generated content into the database
            if generated[key] is not None:
                save_generated(plan.id, topic, language, schema, generated[key])
    
    if generated[key] is None:
        st.info(not_covered)
    
    return generated[key]

