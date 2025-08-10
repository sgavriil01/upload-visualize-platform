from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class UploadResponse(BaseModel):
    """Response model for file upload."""
    dataset_id: str
    filename: str
    row_count: int
    column_count: int
    file_size_mb: float
    upload_timestamp: str


class ColumnInfo(BaseModel):
    """Information about a single column."""
    name: str
    type: str  # 'numeric', 'categorical', 'datetime', 'boolean'
    null_count: int
    unique_count: int
    sample_values: List[Any]
    warnings: List[str]
    
    # Type-specific statistics
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    mean: Optional[float] = None
    median: Optional[float] = None
    std_dev: Optional[float] = None
    
    # For categorical columns
    top_values: Optional[Dict[str, int]] = None
    
    # For datetime columns
    date_format: Optional[str] = None
    min_date: Optional[str] = None
    max_date: Optional[str] = None


class SchemaResponse(BaseModel):
    """Response model for schema analysis."""
    dataset_id: str
    columns: List[ColumnInfo]
    total_rows: int
    sample_data: List[Dict[str, Any]]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    error_code: Optional[str] = None


class QueryRequest(BaseModel):
    """Request model for data queries."""
    dataset_id: str
    x_column: str
    y_column: Optional[str] = None
    aggregation: Optional[str] = None  # 'sum', 'count', 'mean', 'min', 'max'
    group_by: Optional[str] = None
    filters: List[Dict[str, Any]] = []
    limit: Optional[int] = 1000
    order_by: Optional[str] = None


class QueryResponse(BaseModel):
    """Response model for data queries."""
    data: List[Dict[str, Any]]
    metadata: Dict[str, Any]


class ChartConfiguration(BaseModel):
    """Chart configuration model."""
    chart_id: Optional[str] = None
    dataset_id: str
    title: str
    chart_type: str  # 'bar', 'line', 'scatter', 'histogram'
    configuration: Dict[str, Any]
    created_at: Optional[str] = None
