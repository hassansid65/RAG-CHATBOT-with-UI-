# Milvus CSV Upload API

A production-ready FastAPI application that follows MVC design for uploading CSV files and storing text data as vectors in the Milvus vector database using the FastEmbed model (BAAI/bge-small-en-v1.5).

## Features

- **MVC Architecture**: Organized into Models, Controllers, Schemas.
- **CSV Upload**: Accepts CSV files via HTTP POST.
- **Text Embedding**: Uses FastEmbed to generate embeddings for text columns.
- **Milvus Integration**: Stores embeddings and text in Milvus collection.
- **Production-Ready**: Includes logging, error handling, health checks, and Docker support.
- **No Authentication**: As per requirements, no auth or security measures implemented.

## Prerequisites

- Milvus vector database running (default URI: http://localhost:19530)
- Python 3.11 or higher
- Docker (for containerized deployment)

## Installation and Setup

1. **Clone or download the project files.**

2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Ensure Milvus is running:**
   - If using the provided Milvus setup in this workspace, start it as per your configuration.
   - Default connection URI is `http://localhost:19530`.

4. **Run the application:**
   ```
   uvicorn app.main:app --reload
   ```
   The API will be available at `http://localhost:8000`.

## API Endpoints

### POST /upload-csv
Uploads a CSV file and stores the text data as vectors in Milvus.

- **Request**: Multipart/form-data with file upload (CSV)
- **Response**: JSON with status and inserted count
- **Example**:
  ```bash
  curl -X POST -F "file=@sample.csv" http://localhost:8000/upload-csv
  ```

### GET /health
Health check endpoint.

- **Response**: `{"status": "healthy"}`

## CSV Format Requirements

The uploaded CSV file must contain a column named `text`. Other columns are optional.

Example CSV:
```
id,text
1,"This is sample text for embedding."
2,"Another text entry."
```

## Docker Deployment

1. **Build the Docker image:**
   ```
   docker build -t milvus-csv-api .
   ```

2. **Run the container:**
   ```
   docker run -p 8000:8000 milvus-csv-api
   ```
   Ensure Milvus is accessible from the container (e.g., via network configuration).

## Architecture

- **Models** (`app/models/`): Handles Milvus connection, collection management, and data insertion.
- **Controllers** (`app/controllers/`): API endpoint logic.
- **Schemas** (`app/schemas/`): Pydantic models for request/response validation.
- **Main** (`app/main.py`): FastAPI application setup and routing.

## Configuration

- Milvus URI can be configured in `app/models/milvus_model.py` (default: `http://localhost:19530`)
- Embedding model: BAAI/bge-small-en-v1.5 (384 dimensions)
- Collection name: `documents`

## Error Handling

- Invalid file type: 400 Bad Request
- Missing 'text' column: 500 Internal Server Error
- Milvus connection issues: Logged and returns 500

## Logging

Application logs are configured to INFO level and include:
- Collection creation
- Data insertion success/failure
- Error details