from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv 
import os
import sys
from app.services.logger_service import LoggerService
import time
from app.services.openai_service import OpenAIService

class PineconeService: 
    """"
    This class is a pinecone service class

    Usage: To access Pinecone Vector Database
    """
    def __init__(self): 
        
        load_dotenv()
        self.logger = LoggerService()
        self.PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
        self.INDEX_NAME = os.getenv('INDEX_NAME')
        self.MODEL_NAME = os.getenv('MODEL_NAME')
        self.client = Pinecone(api_key=self.PINECONE_API_KEY)
        self.openai_service = OpenAIService()
        self._index = None
        self.logger.info('Initializing Pinecone Client ...')
        

    @property
    def index(self):
        """Connect to the Pinecone index on first use, not at import time."""
        if self._index is None:
            self._index = self.client.Index(self.INDEX_NAME)
        return self._index

    def upsert_vector_data(self, data, namespace): 

        """
        Upserts vector embeddings into the specified Pinecone index namespace.

        Args:
            data (list): A list of dictionaries containing 'id' and 'text' keys.
                         Example: [{'id': '1', 'text': 'sample text'}, ...]
            namespace (str): The namespace in the Pinecone index where vectors should be stored.

        Returns:
            None

        Notes:
            - Embeddings are generated using the specified model.
            - Each vector is stored with its corresponding 'id' and 'text' as metadata.
            - A delay is introduced to ensure the vectors are fully upserted before proceeding.
        """


        try: 
            vectors = []
            embedded_data = self.openai_service.get_openai_api_data_embeddings(data)
            for d, e in zip(data, embedded_data):
                vectors.append({
                    "id": d['id'],
                    "values": e['values'],
                    "metadata": {'text': d['text']}
                })

            self.logger.info('Upserting Data to Index')
            self.index.upsert(
                vectors=vectors,
                namespace=namespace
            )

        except Exception as e: 
            self.logger.warning(f'Error - While storing vector - {e}')


    def query_index_for_vector(self, query, namespace): 
        
        """
        Queries the Pinecone index to retrieve the top matching vectors for a given query.

        Args:
            query (str): The input text query for which similar vectors are retrieved.
            namespace (str): The namespace in the Pinecone index to search within.

        Returns:
            dict: The query results containing the top_k matching vectors with metadata.

        Notes:
            - Converts the input query into an embedding using the specified model.
            - Searches the Pinecone index for the top 3 most relevant vectors.
            - Returns metadata associated with the retrieved vectors but excludes values.
            - Logs retrieval attempts and handles any exceptions encountered.
        """


        try:
            query_embedding = self.openai_service.get_openai_api_query_embeddings(query)

            index = self.index
            
            self.logger.info(f'Retrieving query for vectors from Index - {self.INDEX_NAME}')
            results = index.query(
                vector=query_embedding,
                top_k=3,  # Number of top matches to retrieve
                include_metadata=True,
                namespace=namespace
            )


            return [result["metadata"]["text"] for result in results["matches"]]
        
        except Exception as e: 
            self.logger.error(f'Error - While trying to retrieve query - {e}')

        




        