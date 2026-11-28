from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import config

class ConceptIdentifierAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.5, openai_api_key=config.OPENAI_API_KEY)

    def identify_concept(self, assignment_question: str, correct_answer: str):
        """
        Extracts the core concept behind an assignment question.
        """
        prompt = (
            "You are an AI tutor. Given an assignment question and its correct answer, "
            "identify the core concept being tested.\n\n"
            f"### Assignment Question:\n{assignment_question}\n\n"
            f"### Correct Answer:\n{correct_answer}\n\n"
            "### Output Format:\n"
            "- (Provide a concise topic name, e.g., 'Recursion in Python')"
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content.strip()
