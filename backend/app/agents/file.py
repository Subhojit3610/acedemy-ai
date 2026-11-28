from github import Github
import base64
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import config

class GithubFileSelector:
    def __init__(self, github_repo_url, github_token, branch=None):
        self.github_repo_url = github_repo_url.rstrip('/')
        self.github_token = github_token
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, openai_api_key=config.OPENAI_API_KEY)
        
        # Authenticate with GitHub
        self.github = Github(self.github_token)
        owner, repo_name = self.github_repo_url.split('/')[-2:]
        self.repo = self.github.get_repo(f"{owner}/{repo_name}")
        
        # Set branch (use default if not specified)
        self.branch = branch or self.repo.default_branch

    def list_github_files(self):
        try:
            contents = self.repo.get_contents("", ref=self.branch)
            files = []
            while contents:
                file_content = contents.pop(0)
                if file_content.type == "dir":
                    contents.extend(self.repo.get_contents(file_content.path, ref=self.branch))
                else:
                    files.append(file_content.path)
            return files
        except Exception as e:
            print(f"Error fetching file list from branch {self.branch}: {e}")
            return []

    def get_file_content(self, file_path):
        try:
            file = self.repo.get_contents(file_path, ref=self.branch)
            content = base64.b64decode(file.content).decode("utf-8")
            return content
        except Exception as e:
            print(f"Error retrieving {file_path} from branch {self.branch}: {e}")
            return ""

    def select_relevant_files(self, bug_description: str):
        all_files = self.list_github_files()
        if not all_files:
            return {"file_structure": [], "relevant_files": {}, "file_contents": {}}
        
        prompt = (
            "You are an AI assistant analyzing a software project. Based on the bug description provided, "
            "identify which files from the following list are most relevant to debugging this issue. "
            "Return only a list of file names that should be examined.\n\n"
            f"{bug_description}\n\n"
            + "\n".join(all_files) + "\n\n"
            "in backend there is a file called main.py that is very imp and that should be examined every time"
        )
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        relevant_files = [line.strip('- ') for line in response.content.split("\n") if line.strip()]
        
        file_contents = {}
        for file in relevant_files:
            if file:
                file_contents[file] = self.get_file_content(file)
        
        return {"relevant_files": relevant_files, "file_contents": file_contents}


_selector = None


def get_file_selector() -> GithubFileSelector:
    """Create the GitHub file selector on first use, from environment settings."""
    global _selector
    if _selector is None:
        if not config.GITHUB_TOKEN or not config.GITHUB_REPO_URL:
            raise RuntimeError("GITHUB_TOKEN and GITHUB_REPO_URL must be set in .env")
        _selector = GithubFileSelector(config.GITHUB_REPO_URL, config.GITHUB_TOKEN)
    return _selector
