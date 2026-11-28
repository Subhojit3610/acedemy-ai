from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import config

class BugFixingAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, openai_api_key=config.OPENAI_API_KEY)

    def assist_admin(self, bug_description: str, code_base: dict):
        """
        Analyze a bug report and suggest potential fixes.
        """

        prompt = (
            "You are an expert in web development programming.\n"
            "I have encountered a bug in my project, and I need your help in identifying the issue. Below are the details:\n\n"
            "Bug Description:\n{bug_description}\n\n"
            "Relevant File(s):\n{relevant_files}\n\n"
            "File Content:\n{file_contents}\n\n"
            "Based on this information, please analyze:\n"
            "1. Where the issue might be (specific lines or files).\n"
            "2. What might be causing it (logical errors, missing dependencies, syntax issues, misconfigurations, etc.).\n"
            "3. If any implementation is incomplete or if I need to add/change something."
        ).format(
            bug_description=bug_description,
            relevant_files=", ".join(code_base.get('relevant_files', [])),  # Joining list of filenames
            file_contents="\n\n".join(
                f"File: {file_name}\n{file_content}" 
                for file_name, file_content in code_base.get('file_contents', {}).items()
            )  # Formatting file content properly
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

