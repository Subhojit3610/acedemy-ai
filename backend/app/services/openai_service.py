from openai import OpenAI
from dotenv import load_dotenv
import os
from app.services.logger_service import LoggerService

class OpenAIService: 


    def __init__(self):
        load_dotenv()
        self.OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=self.OPENAI_API_KEY)
        self.model = os.getenv('MODEL_NAME')
        self.logger = LoggerService()
        self.logger.info('Initializing OpenAI Client ...')
    
    def get_openai_api_data_embeddings(self, data): 
        """
        Generates embeddings for a list of text data using OpenAI's text-embedding-3-small model.

        Args:
            data (list of dict): A list of dictionaries, each containing an "id" and a "text" key.

        Returns:
            list of dict: A list of dictionaries, each containing the original "id" and its corresponding embedding values.
        """

        try:
            texts = [item["text"] for item in data]
            response = self.client.embeddings.create(
            input=texts,
            model=self.model
            )

            embedded_data = [
                {
                    "id": data[i]["id"],
                    "values": response.data[i].embedding
                }
                for i in range(len(data))
            ]

            self.logger.info('Completed - Embedding the query')

            return embedded_data
        
        except Exception as e: 
            self.logger.error(f'Error - While retrieving embeddings for the data - {e}')



    def get_openai_api_query_embeddings(self, query): 
        """
        Generates an embedding for a given query string using OpenAI's text-embedding-3-small model.

        Args:
            query (str): The input query string.

        Returns:
            list: The embedding vector corresponding to the input query.
        """

        try:
            query_response = self.client.embeddings.create(
                input=query,
                model=self.model
            )

            query_embedding = query_response.data[0].embedding
            self.logger.info('Completed - Embedding the query') 
            return query_embedding 
        
        except Exception as e: 
            self.logger.error(f'Error - While retrieving embeddings for the query - {e}')

        