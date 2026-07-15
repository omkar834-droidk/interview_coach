from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from core.state import InterviewState


from core.state import InterviewState
import os

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# Node 1: JD Analyzer
def analyze_jd(state: InterviewState) -> InterviewState:
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert interviewer."),
        ("human", """
        Job Description: {jd}
        Resume: {resume}
        
        Generate 5 technical interview questions
        based on the JD and resume.
        Return as numbered list only.
        """)
    ])
    chain = prompt | llm
    result = chain.invoke({
        "jd": state["job_description"],
        "resume": state["resume"]
    })
    questions = result.content.strip().split("\n")
    questions = [q for q in questions if q.strip()]
    return {
        "questions": questions,
        "current_question": 0,
        "all_feedback": []
    }

# Node 2: Question Generator
def get_question(state: InterviewState) -> InterviewState:
    idx = state["current_question"]
    current_q = state["questions"][idx]
    print(f"\nQuestion {idx+1}: {current_q}")
    return state

# Node 3: Evaluate Answer
def evaluate_answer(state: InterviewState) -> InterviewState:
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a strict but fair interviewer."),
        ("human", """
        Question: {question}
        Candidate Answer: {answer}
        
        Evaluate the answer:
        1. Score (1-10)
        2. What was good
        3. What was missing
        4. Ideal answer
        
        Format:
        Score: X/10
        Good: ...
        Missing: ...
        Ideal: ...
        """)
    ])
    chain = prompt | llm
    idx = state["current_question"]
    result = chain.invoke({
        "question": state["questions"][idx],
        "answer": state["user_answer"]
    })
    
    # Score extract kar
    lines = result.content.split("\n")
    score = 5  # default
    for line in lines:
        if "Score:" in line:
            try:
                score = int(line.split(":")[1].strip().split("/")[0])
            except:
                score = 5
    
    feedback_entry = {
        "question": state["questions"][idx],
        "answer": state["user_answer"],
        "feedback": result.content,
        "score": score
    }
    
    all_feedback = state.get("all_feedback", [])
    all_feedback.append(feedback_entry)
    
    return {
        "feedback": result.content,
        "score": score,
        "all_feedback": all_feedback,
        "current_question": state["current_question"] + 1
    }

# Node 4: Final Report
def generate_report(state: InterviewState) -> InterviewState:
    all_fb = state["all_feedback"]
    avg_score = sum(f["score"] for f in all_fb) / len(all_fb)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an interview coach."),
        ("human", """
        Interview feedback:
        {feedback}
        
        Average Score: {avg}/10
        
        Generate a final report:
        1. Overall Performance
        2. Top 3 Strengths
        3. Top 3 Areas to Improve
        4. Study Recommendations
        5. Final Verdict (Ready/Not Ready)
        """)
    ])
    chain = prompt | llm
    result = chain.invoke({
        "feedback": str(all_fb),
        "avg": round(avg_score, 1)
    })
    return {"final_report": result.content}