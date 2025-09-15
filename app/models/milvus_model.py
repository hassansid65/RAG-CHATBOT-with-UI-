from langchain_google_genai import GoogleGenerativeAI
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain.memory import ConversationBufferMemory
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.config import settings
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MilvusModel:
    def __init__(self):
        # Initialize embeddings using direct FastEmbed
        from fastembed import TextEmbedding
        self.fastembed_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

        # Milvus connection parameters from config
        connections.connect("default", host=settings.milvus_host, port=settings.milvus_port)
        self.collection_name = "documents"

        # Initialize Gemini model with API key from config
        self.llm = GoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=settings.google_api_key)

        # Memory for conversations
        self.memory = ConversationBufferMemory()

        # Collection will be created when needed
        self.collection = None

    def _create_collection_if_not_exists(self):
        try:
            utility.drop_collection(self.collection_name)
        except:
            pass

        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=384)
        ]
        schema = CollectionSchema(fields, "Documents collection")
        self.collection = Collection(self.collection_name, schema)

        # Create index
        index_params = {"metric_type": "IP", "index_type": "FLAT", "params": {}}
        self.collection.create_index("vector", index_params)
        self.collection.load()
        logger.info(f"Collection {self.collection_name} created and loaded.")

    def _get_collection(self):
        if self.collection is None:
            collections = utility.list_collections()
            if self.collection_name not in collections:
                self._create_collection_if_not_exists()
            else:
                self.collection = Collection(self.collection_name)
                self.collection.load()
        return self.collection

    def insert_csv_data(self, csv_content: str):
        try:
            df = pd.read_csv(pd.io.common.StringIO(csv_content))
            if 'text' not in df.columns:
                # Concatenate all columns into text for embedding
                texts = []
                for _, row in df.iterrows():
                    text = ' '.join(str(value) for value in row.values)
                    texts.append(text)
            else:
                texts = df['text'].tolist()

            # Generate embeddings using direct FastEmbed
            vectors = list(self.fastembed_model.embed(texts))

            # Prepare data for insertion
            data = []
            for i, (text, vector) in enumerate(zip(texts, vectors)):
                data.append({
                    "text": text,
                    "vector": vector
                })

            # Insert into Milvus
            collection = self._get_collection()
            collection.insert(data)
            collection.flush()

            logger.info(f"Inserted {len(data)} documents into Milvus.")
            return {"status": "success", "inserted_count": len(data)}
        except Exception as e:
            logger.error(f"Error inserting data: {str(e)}")
            raise e

    def search_similar(self, question: str, top_k=5):
        try:
            # Generate query vector using direct FastEmbed
            query_vector = list(self.fastembed_model.embed([question]))[0]

            # Search in Milvus
            collection = self._get_collection()
            search_param = {"metric_type": "IP", "params": {}}
            results = collection.search(
                data=[query_vector],
                anns_field="vector",
                param=search_param,
                limit=top_k,
                output_fields=["text"]
            )

            similar_documents = []
            for hits in results:
                for hit in hits:
                    similar_documents.append({
                        "text": hit.entity.text,
                        "score": float(hit.distance if hasattr(hit, 'distance') else hit.score)
                    })

            return similar_documents
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            return []

    def rag_answer(self, question: str, top_k=5):
        try:
            # Get similar documents
            similar_docs = self.search_similar(question, top_k)

            if similar_docs:
                # Prepare context
                context = "\n".join([doc["text"] for doc in similar_docs])

                # Create prompt
                prompt = f"""
                Use the following context to answer the question.
                If you don't know the answer, just say that you don't know.

                Context:
                {context}

                Question: {question}

                Answer:
                """

                # Generate answer using LangChain LLM
                response = self.llm.invoke(prompt)
                answer = response.content if hasattr(response, 'content') else str(response)
            else:
                answer = "No relevant documents found in the database."

            return answer
        except Exception as e:
            logger.error(f"Error in RAG: {str(e)}")
            return "Sorry, I encountered an error processing your question."