from langchain_google_genai import GoogleGenerativeAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferWindowMemory
from app.schemas.chatbot import ChatRequest, ChatResponse
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Initialize LangChain components with config
llm = GoogleGenerativeAI(model="gemini-2.0-flash-exp", google_api_key=settings.google_api_key)

# Dictionary to store conversation chains for different sessions
conversation_chains = {}

def get_conversation_chain(session_id: str):
    """Get or create a conversation chain with memory for a session."""
    if session_id not in conversation_chains:
        # Create new memory with window of 10 interactions
        memory = ConversationBufferWindowMemory(k=10)

        # Create conversation chain with persistent memory
        conversation_chains[session_id] = ConversationChain(
            llm=llm,
            memory=memory,
            verbose=False
        )

    return conversation_chains[session_id]

async def chat_with_gemini(request: ChatRequest):
    try:
        # Get conversation chain for this session
        chat_chain = get_conversation_chain(request.session_id)

        # Use LangChain chain to generate response
        response = chat_chain.run(input=request.question)
        return ChatResponse(answer=response, session_id=request.session_id)
    except Exception as e:
        logger.error(f"Error in LangChain chat: {str(e)}")
        return ChatResponse(
            answer="Sorry, I encountered an error.",
            session_id=request.session_id
        )