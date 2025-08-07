

import streamlit as st
from dotenv import load_dotenv
from ingest.loader import load_pdf
from ingest.vector_store import create_vector_store
from chains.question_generator import get_question_chain
from chains.feedback import get_feedback_chain
import random

# Init
load_dotenv()
st.set_page_config(page_title="Study Buddy", page_icon="📚")
st.title("📚 Study Buddy Chatbot")

# Session state for memory
if "question" not in st.session_state:
    st.session_state.question = None
    st.session_state.context = None
    st.session_state.history = []
    st.session_state.feedback = None

# Load and index content
@st.cache_resource
def setup_vector_store():
    docs = load_pdf("data/biology_guide.pdf")  # You can make this dynamic later
    return create_vector_store(docs)

db = setup_vector_store()
q_chain = get_question_chain()
f_chain = get_feedback_chain()

# Sidebar
st.sidebar.header("Options")
topic = st.sidebar.text_input("Enter a topic (e.g., photosynthesis)", value="photosynthesis")
if st.sidebar.button("🔄 New Question"):
    retrieved = db.similarity_search(topic)
    context = random.choice(retrieved).page_content
    question = q_chain.run(context=context)

    st.session_state.question = question
    st.session_state.context = context
    st.session_state.feedback = None

# Main interaction
if st.session_state.question:
    st.markdown("### 🧠 Question")
    st.write(st.session_state.question)

    answer = st.text_input("✍️ Your Answer", key="user_input")

    if st.button("✅ Submit Answer"):
        feedback = f_chain.run(
            question=st.session_state.question,
            user_answer=answer,
            context=st.session_state.context,
        )
        st.session_state.feedback = feedback
        st.session_state.history.append({
            "question": st.session_state.question,
            "answer": answer,
            "feedback": feedback
        })

if st.session_state.feedback:
    st.markdown("### 🔍 Feedback")
    st.success(st.session_state.feedback)

# Show past Q&A
if len(st.session_state.history) > 0:
    with st.expander("📜 Review Past Questions"):
        for i, item in enumerate(reversed(st.session_state.history), 1):
            st.markdown(f"**Q{i}:** {item['question']}")
            st.markdown(f"**Your Answer:** {item['answer']}")
            st.markdown(f"**Feedback:** {item['feedback']}")
            st.markdown("---")
