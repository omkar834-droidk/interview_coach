import streamlit as st
from core.graph import build_graph
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 AI Interview Coach")
st.caption("Powered by LangGraph + Groq")

# Session state
if "graph" not in st.session_state:
    st.session_state.graph = build_graph()
if "state" not in st.session_state:
    st.session_state.state = None
if "stage" not in st.session_state:
    st.session_state.stage = "input"

# Stage 1 — Input
if st.session_state.stage == "input":
    col1, col2 = st.columns(2)
    with col1:
        jd = st.text_area("📋 Job Description", height=200)
    with col2:
        resume = st.text_area("📄 Your Resume", height=200)
    
    if st.button("🚀 Start Interview", use_container_width=True):
        if jd and resume:
            with st.spinner("Generating questions..."):
                state = st.session_state.graph.invoke({
                    "job_description": jd,
                    "resume": resume,
                    "questions": [],
                    "current_question": 0,
                    "user_answer": "",
                    "feedback": "",
                    "score": 0,
                    "all_feedback": [],
                    "final_report": ""
                })
                st.session_state.state = state
                st.session_state.q_idx = 0
                st.session_state.stage = "interview"
                st.rerun()

# Stage 2 — Interview
elif st.session_state.stage == "interview":
    state = st.session_state.state
    questions = state["questions"]
    idx = st.session_state.q_idx
    
    if idx < len(questions):
        st.progress((idx) / len(questions))
        st.subheader(f"Question {idx+1} of {len(questions)}")
        st.info(questions[idx])
        
        answer = st.text_area("Your Answer:", height=150)
        
        if st.button("Submit Answer ➡️"):
            with st.spinner("Evaluating..."):
                new_state = {**state, 
                            "user_answer": answer,
                            "current_question": idx}
                result = st.session_state.graph.invoke(new_state)
                
                st.session_state.state = result
                st.session_state.q_idx = idx + 1
                
                # Show feedback
                st.success("Feedback:")
                st.write(result["feedback"])
                
                if st.session_state.q_idx >= len(questions):
                    st.session_state.stage = "report"
                st.rerun()

# Stage 3 — Final Report
elif st.session_state.stage == "report":
    state = st.session_state.state
    st.balloons()
    st.subheader("🏆 Final Interview Report")
    st.write(state["final_report"])
    
    if st.button("🔄 Start New Interview"):
        st.session_state.stage = "input"
        st.session_state.state = None
        st.rerun()