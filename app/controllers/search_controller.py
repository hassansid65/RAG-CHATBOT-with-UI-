from app.models.milvus_model import MilvusModel
from app.schemas.search import SearchRequest, SearchResponse, SimilarDocument
import logging

logger = logging.getLogger(__name__)

# Initialize the model (API key loaded from config)
milvus_model = MilvusModel()

async def search_similar_documents(request: SearchRequest):
    try:
        results = milvus_model.search_similar(request.question, request.top_k)
        similar_docs = []
        for doc in results:
            # Adapt to SimilarDocument schema
            similar_docs.append(SimilarDocument(
                id=0,  # LangChain doesn't provide IDs, use 0
                text=doc["text"],
                score=0.0  # LangChain doesn't provide scores in similarity_search
            ))
        return SearchResponse(status="success", results=similar_docs)
    except Exception as e:
        logger.error(f"Error in search: {str(e)}")
        return SearchResponse(status="error", results=[])