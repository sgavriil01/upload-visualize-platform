from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import uuid
import shutil
import logging
from pathlib import Path
from dotenv import load_dotenv

from app.models import UploadResponse, SchemaResponse, ErrorResponse
from app.database import DatabaseManager
from app.type_inference import TypeInferenceEngine
from app.utils import validate_file, get_file_size_mb

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Upload & Visualize API",
    description="Transform CSV uploads into instant data insights",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
db_manager = DatabaseManager()
type_engine = TypeInferenceEngine()

# Configuration
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", 50))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./uploads"))
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Upload & Visualize API is running", "status": "healthy"}


@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "upload_dir": str(UPLOAD_DIR.absolute()),
        "max_file_size_mb": MAX_FILE_SIZE_MB
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process a CSV file.
    
    Returns dataset_id and basic file information.
    """
    try:
        # Validate file
        validation_result = validate_file(file, MAX_FILE_SIZE_MB)
        if not validation_result["valid"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=validation_result["error"]
            )
        
        # Generate unique dataset ID
        dataset_id = str(uuid.uuid4())
        
        # Save file
        file_path = UPLOAD_DIR / f"{dataset_id}.csv"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file info
        file_size_mb = get_file_size_mb(file_path)
        
        # Basic CSV analysis (row/column count)
        import pandas as pd
        try:
            df = pd.read_csv(file_path)
            row_count = len(df)
            column_count = len(df.columns)
        except Exception as e:
            # Clean up file on parsing error
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to parse CSV file: {str(e)}"
            )
        
        # Store dataset metadata
        dataset_info = {
            "dataset_id": dataset_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "row_count": row_count,
            "column_count": column_count,
            "file_size_mb": file_size_mb,
            "upload_timestamp": pd.Timestamp.now().isoformat()
        }
        
        db_manager.store_dataset_metadata(dataset_id, dataset_info)
        
        logger.info(f"Successfully uploaded file {file.filename} as dataset {dataset_id}")
        
        return UploadResponse(
            dataset_id=dataset_id,
            filename=file.filename,
            row_count=row_count,
            column_count=column_count,
            file_size_mb=file_size_mb,
            upload_timestamp=dataset_info["upload_timestamp"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during upload: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during file upload"
        )


@app.get("/schema/{dataset_id}", response_model=SchemaResponse)
async def get_schema(dataset_id: str):
    """
    Get schema analysis and statistics for a dataset.
    """
    try:
        # Get dataset metadata
        dataset_info = db_manager.get_dataset_metadata(dataset_id)
        if not dataset_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dataset not found"
            )
        
        # Load and analyze data
        file_path = Path(dataset_info["file_path"])
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dataset file not found"
            )
        
        # Perform type inference and generate statistics
        schema_analysis = type_engine.analyze_dataset(file_path)
        
        return SchemaResponse(
            dataset_id=dataset_id,
            columns=schema_analysis["columns"],
            total_rows=schema_analysis["total_rows"],
            sample_data=schema_analysis["sample_data"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing schema for dataset {dataset_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error analyzing dataset schema"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
