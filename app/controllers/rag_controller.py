from app.models.milvus_model import MilvusModel
from app.schemas.rag import RagRequest, RagResponse
import logging

logger = logging.getLogger(__name__)

# Initialize Milvus model (API key loaded from config)
milvus_model = MilvusModel()

async def rag_chat(request: RagRequest):
    try:
        # Use LangChain RAG chain to get answer
        answer = milvus_model.rag_answer(request.question, request.top_k)
        
        # Get sources (similar documents)
        sources = milvus_model.search_similar(request.question, request.top_k)
        
        return RagResponse(answer=answer, sources=sources)
    except Exception as e:
        logger.error(f"Error in LangChain RAG: {str(e)}")
        return RagResponse(answer="Sorry, I encountered an error.", sources=[])