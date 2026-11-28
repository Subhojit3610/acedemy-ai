from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import config
from app.agents.concept_identifier_agent import ConceptIdentifierAgent

class PracticeEvaluatorAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5, openai_api_key=config.OPENAI_API_KEY)
        self.concept_identifier = ConceptIdentifierAgent() 

    def evaluate_student_submission(self, assignment_question: str, correct_answer: str, student_answer: str):
        """
        Compare student's answer with the correct answer, identify mistakes,
        and generate extra practice questions on the same concept.
        """

        core_concept = self.concept_identifier.identify_concept(assignment_question, correct_answer)

        prompt = (
            "You are an AI tutor analyzing a student's assignment submission.\n"
            "Compare the student's answer with the correct answer and identify mistakes.\n"
            "Generate your output in such a way that it feels you are talking to the student\n"
            f"### Core Concept: {core_concept}\n\n"
            f"### Assignment Question:\n{assignment_question}\n\n"
            f"### Correct Answer:\n{correct_answer}\n\n"
            f"### Student's Answer:\n{student_answer}\n\n"
            "### Output Format:\n"
            "**Mistakes Identified:**\n"
            "- (List common misconceptions or errors in the student's answer)\n\n"
            "**Extra Practice Questions:**\n"
            "- (Generate 2-3 focused questions that will help correct the student's understanding)\n"
            "### Example Response:\n"
            "**Mistakes Identified:**\n"
            "- Your definition is vague and lacks clarity on function self-calling.\n"
            "- No example is provided, making the explanation incomplete.\n\n"
            "**Extra Practice Questions:**\n"
            "1. What is the primary purpose of recursion in programming?\n"
            "2. Write a simple recursive function to calculate the factorial of a number.\n"
            "3. How does a recursive function differ from an iterative approach?"
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        # Parse the response to separate questions and answers
        content = response.content
        mistakes_section = ""
        questions_section = ""
        answers_section = ""
        
        if "**Mistakes Identified:**" in content:
            parts = content.split("**Extra Practice Questions:**")
            if len(parts) >= 2:
                mistakes_section = parts[0].strip()
                questions_answers = parts[1].strip()
                
                # If there are answers section, separate it
                if "**Correct Answers for Practice Questions:**" in questions_answers:
                    qa_parts = questions_answers.split("**Correct Answers for Practice Questions:**")
                    questions_section = qa_parts[0].strip()
                    answers_section = qa_parts[1].strip() if len(qa_parts) > 1 else ""
                else:
                    questions_section = questions_answers
        
        return {
            "assignment_question": assignment_question,
            "core_concept": core_concept,
            "feedback": {
                "mistakes": mistakes_section,
                "questions": questions_section,
                "answers": answers_section
            }
        }
