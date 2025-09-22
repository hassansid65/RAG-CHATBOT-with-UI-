from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from app.controllers.csv_upload_controller import upload_csv
from app.schemas.upload import UploadResponse
from app.controllers.search_controller import search_similar_documents
from app.schemas.search import SearchRequest, SearchResponse
from app.controllers.chatbot_controller import chat_with_gemini
from app.schemas.chatbot import ChatRequest, ChatResponse
from app.controllers.rag_controller import rag_chat
from app.schemas.rag import RagRequest, RagResponse

app = FastAPI(title="Milvus CSV Upload and Search API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.post("/upload-csv", response_model=UploadResponse)
async def upload_csv_endpoint(file: UploadFile = File(...)):
    """
    Upload a CSV file to store text data in Milvus vector database.
    The CSV must contain a 'text' column.
    """
    return await upload_csv(file)

@app.post("/search", response_model=SearchResponse)
async def search_endpoint(request: SearchRequest):
    """
    Search for similar documents in Milvus based on a question.
    """
    return await search_similar_documents(request)

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Chat with Gemini AI for general question answering.
    """
    return await chat_with_gemini(request)

@app.post("/rag", response_model=RagResponse)
async def rag_endpoint(request: RagRequest):
    """
    RAG-powered question answering based on uploaded documents.
    """
    return await rag_chat(request)

@app.get("/health")
def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy"}