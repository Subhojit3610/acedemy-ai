from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import config

class ProgrammingMentorAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5, openai_api_key=config.OPENAI_API_KEY)

    def evaluate_optimized_solution(self, coding_question: str, student_code: str):
        """
        Analyze a student's code submission and provide structured feedback.
        This function evaluates the code based on correctness and efficiency.
        """
        prompt = (
            "You are an AI **Programming Mentor**. Your task is to evaluate a student's code submission "
            "and provide **structured feedback** based on its correctness and efficiency.\n\n"
            "## **Case 1: Some Test Cases Fail**  \n"
            "If any test cases **fail**, do the following:  \n"
            "- Identify the exact errors in the student's code.  \n"
            "- Explain the reason for failure in concise, technical terms.  \n"
            "- Provide a **corrected version** of the code.  \n\n"
            "## **Case 2: All Test Cases Pass**  \n"
            "If all test cases **pass**, do the following:  \n"
            "- Review the code for **efficiency** and **best practices**.  \n"
            "- Suggest only **necessary** improvements (e.g., better algorithms, cleaner syntax, readability).  \n"
            "- If the solution is already optimal, state: **'The solution is already optimal.'**  \n\n"
            "### **Inputs:**  \n"
            "**Coding Question:**  \n"
            f"{coding_question}\n\n"
            "**Student's Code:**  \n"
            "```python\n"
            f"{student_code}\n"
            "```"
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content
