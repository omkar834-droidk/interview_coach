from typing import TypedDict, List

class InterviewState(TypedDict):
    job_description: str
    resume: str
    questions: List[str]
    current_question: int
    user_answer: str
    feedback: str
    score: int
    all_feedback: List[dict]
    final_report: str