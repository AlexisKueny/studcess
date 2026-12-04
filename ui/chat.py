import streamlit as st
import logging

from app.rag.models import ContentType, Course, Language
from app.rag.pipeline import answer_question

logger = logging.getLogger(__name__)

st.set_page_config(page_title="Studcess",page_icon="🧑‍🎓")
st.title("Stuccess chat")

with st.sidebar:
    st.header("Filters")
    
    course = st.selectbox("Course", list(Course))
    content_type = st.selectbox("Content Type", list(ContentType))
    language = st.selectbox("Language", list(Language))
    
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
        
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input("Ask a question about your course material"):
    st.session_state.messages.append({"role":"user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the course material..."):
                result = answer_question(prompt,course,content_type,language)
        
        except Exception:
            logger.exception("answer_question failed")
            st.error("An error occurred while processing your request.")
            st.stop()
        
        st.markdown(result.answer)
        
    st.session_state.messages.append({"role":"assistant", "content": result.answer})
