from fastapi import UploadFile, File, HTTPException
from app.models.milvus_model import MilvusModel
from app.schemas.upload import UploadResponse
from fastapi import UploadFile, File, HTTPException
import logging

logger = logging.getLogger(__name__)

# Initialize the model (API key loaded from config)
milvus_model = MilvusModel()

async def upload_csv(file: UploadFile = File(...)):
    try:
        if file.content_type != "text/csv":
            raise HTTPException(status_code=400, detail="File must be a CSV")

        content = await file.read()
        csv_content = content.decode('utf-8')

        result = milvus_model.insert_csv_data(csv_content)

        return UploadResponse(**result)
    except Exception as e:
        logger.error(f"Error processing upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))