from app.services.pinecone_service import PineconeService

class ResourceRecommenderService:


    def __init__(self):
        self.pinecone_service = PineconeService()
        

    def retrieve_similarity_results_from_resource_match(self, query): 
        
        jon_kleinberg_data = self.pinecone_service.query_index_for_vector(query, 'algorithm_design_by_jon_kleinberg')
        return jon_kleinberg_data


    def generate_prompt(self, user_query, search_results):
        """
        Generates a prompt for a resource recommendation assistant to suggest relevant book sections
        based on the user's query and similarity search results.
        
        Parameters:
        - user_query (str): The user's search query.
        - search_results (list/dict): Search results retrieved from Pinecone similarity search.

        Returns:
        - str: A well-structured prompt guiding the assistant's response.
        """

        prompt = f"""
        You are a resource recommendation assistant. Your task is to recommend the most relevant book sections
        based on the user's query. Provide key details such as the *book title, author, chapter, subheading (if available), and page number*.
        
        ### *Guidelines for Generating Recommendations:*
        - Extract the *book title* and *author* from the metadata.
        - Summarize the relevant content from the search results.
        - If available, include *chapter and subheading* details for more precise recommendations.
        - If the query is ambiguous, suggest the *closest match based on similarity scores*.
        -In case relevant information is not present in the pinecone database please refer to the internet for the closest result.

        ### *User Query:*
        "{user_query}"

        ### *Search Results (from Pinecone similarity search):*
        {search_results}

        ### *Response Format:*
        Provide recommendations in the following structured format:

        *Example Query:*  
        "How does DFS work in graph traversal?"

        *Expected Response format:*
        "To understand how DFS (Depth-First Search) works, refer to the following sections from relevant books:"

        1. *Book:* Algorithm Design  
        *Author:* Jon Kleinberg  
        *Chapter:* Graph Algorithms  
        *Subheading:* Depth-First Search  
        *Page:* 84  
        *Description:* Explains the algorithm and procedure for DFS in graph traversal.

        2. *Book:* Introduction to Algorithms  
        *Author:* Thomas H. Cormen  
        *Chapter:* Depth-First Search  
        *Subheading:* Recursive Implementation  
        *Page:* 90  
        *Description:* Covers DFS, its recursive implementation, and time complexity analysis.

        *If no exact match is found, provide the most relevant information available.*  
        """

        return prompt