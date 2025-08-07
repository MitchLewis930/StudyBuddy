import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dotenv import load_dotenv
from ingest.loader import load_pdf
from ingest.vector_store import create_vector_store
from chains.question_generator import get_question_chain
from chains.feedback import get_feedback_chain
import random
import json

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

# Sidebar
st.sidebar.header("Options")
uploaded_file = st.sidebar.file_uploader("📄 Upload a PDF study guide", type=["pdf"])
topic = st.sidebar.text_input("Enter a topic (e.g., photosynthesis)", value="")

# Load and index content
@st.cache_resource
def setup_vector_store(uploaded_file=None):
    if uploaded_file is not None:
        docs = load_pdf(uploaded_file)
    else:
        docs = load_pdf(open("sample.pdf", "rb"))  # fallback

    return create_vector_store(docs)

if uploaded_file is not None:
    db = setup_vector_store(uploaded_file)
    q_chain = get_question_chain()
    f_chain = get_feedback_chain()



    def load_new_question():
        retrieved = db.similarity_search(topic)
        context = random.choice(retrieved).page_content

        full_question = q_chain.invoke({"context": context}).content
        parts = full_question.strip().split("Answer:")
        display_question = parts[0].strip()
        correct_answer = parts[1].strip() if len(parts) > 1 else None

        st.session_state.question = display_question
        st.session_state.correct_answer = correct_answer
        st.session_state.context = context
        st.session_state.feedback = None

    # Auto-load a question on first run
    if st.session_state.question is None:
        load_new_question()

    # Sidebar manual reload
    if st.sidebar.button("🔄 New Question"):
        load_new_question()

    # Main interaction
    if st.session_state.question:
        st.markdown("### 🧠 Question")
        st.markdown(st.session_state.question)

        answer = st.text_input("✍️ Your Answer", key="user_input")

        if st.button("✅ Submit Answer"):
            feedback = f_chain.invoke({"question":st.session_state.question,
                                    "user_answer": answer,
                                    "correct_answer":st.session_state.correct_answer,
                                    "context":st.session_state.context
                                    }
            ).content

            try:
                feedback_data = json.loads(feedback)
                is_correct = feedback_data.get("correct", False)
                feedback_text = feedback_data.get("feedback", "No feedback returned.")
                print(feedback)
            except Exception as e:
                is_correct = False
                feedback_text = f"⚠️ Error parsing feedback: {e}\nRaw response:\n{feedback}"

            st.session_state.feedback = feedback_text
            st.session_state.history.append({
                "question": st.session_state.question,
                "answer": answer,
                "correct_answer": st.session_state.correct_answer,
                "feedback": feedback_text
            })

            if st.session_state.feedback:
                st.markdown("### 🔍 Feedback")
                if is_correct:
                    st.success(feedback_text)
                else:
                    st.error(feedback_text)

    # Show past Q&A
    if len(st.session_state.history) > 0:
        with st.expander("📜 Review Past Questions"):
            for i, item in enumerate(reversed(st.session_state.history), 1):
                st.markdown(f"**Q{i}:** {item['question']}")
                st.markdown(f"**Your Answer:** {item['answer']}")
                st.markdown(f"**Correct Answer:** {item['correct_answer']}")
                st.markdown(f"**Feedback:** {item['feedback']}")
                st.markdown("---")
else:
    st.info("Please upload a PDF study guide to begin.")
