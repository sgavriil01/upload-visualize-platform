import os
from pathlib import Path
from typing import Dict, Any
from fastapi import UploadFile
import mimetypes


def validate_file(file: UploadFile, max_size_mb: int) -> Dict[str, Any]:
    """
    Validate uploaded file for type, size, and basic security.
    
    Args:
        file: FastAPI UploadFile object
        max_size_mb: Maximum allowed file size in MB
    
    Returns:
        Dictionary with validation result and error message if any
    """
    # Check if file is provided
    if not file.filename:
        return {"valid": False, "error": "No file provided"}
    
    # Check file extension
    allowed_extensions = {'.csv', '.xlsx', '.xls'}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        return {
            "valid": False, 
            "error": f"File type not allowed. Supported formats: {', '.join(allowed_extensions)}"
        }
    
    # Check MIME type
    mime_type, _ = mimetypes.guess_type(file.filename)
    allowed_mimes = {
        'text/csv', 
        'application/csv',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    }
    
    if mime_type and mime_type not in allowed_mimes:
        return {"valid": False, "error": "Invalid file type detected"}
    
    # Check file size (if available)
    if hasattr(file, 'size') and file.size:
        size_mb = file.size / (1024 * 1024)
        if size_mb > max_size_mb:
            return {
                "valid": False, 
                "error": f"File too large. Maximum size: {max_size_mb}MB, got: {size_mb:.1f}MB"
            }
    
    # Basic filename validation (prevent path traversal)
    if '..' in file.filename or '/' in file.filename or '\\' in file.filename:
        return {"valid": False, "error": "Invalid filename"}
    
    return {"valid": True, "error": None}


def get_file_size_mb(file_path: Path) -> float:
    """Get file size in megabytes."""
    try:
        size_bytes = file_path.stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent security issues.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename safe for filesystem
    """
    # Remove path components
    filename = os.path.basename(filename)
    
    # Replace problematic characters
    problematic_chars = '<>:"/\\|?*'
    for char in problematic_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    name, ext = os.path.splitext(filename)
    if len(name) > 100:
        name = name[:100]
    
    return name + ext


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def validate_column_name(column_name: str) -> bool:
    """
    Validate column name for SQL safety.
    
    Args:
        column_name: Column name to validate
    
    Returns:
        True if column name is safe to use in SQL queries
    """
    if not column_name:
        return False
    
    # Check for SQL injection patterns
    dangerous_patterns = [
        ';', '--', '/*', '*/', 'DROP', 'DELETE', 'INSERT', 'UPDATE',
        'UNION', 'SELECT', 'CREATE', 'ALTER', 'EXEC'
    ]
    
    upper_column = column_name.upper()
    for pattern in dangerous_patterns:
        if pattern in upper_column:
            return False
    
    return True


def create_safe_table_name(dataset_id: str) -> str:
    """Create a safe table name from dataset ID."""
    # Remove any non-alphanumeric characters except underscores and hyphens
    safe_name = ''.join(c if c.isalnum() or c in '-_' else '_' for c in dataset_id)
    
    # Ensure it starts with a letter or underscore
    if safe_name and not (safe_name[0].isalpha() or safe_name[0] == '_'):
        safe_name = 'dataset_' + safe_name
    
    return safe_name or 'dataset_unknown'


def get_sample_data_for_display(data: list, max_rows: int = 100) -> list:
    """
    Get a sample of data for display purposes.
    
    Args:
        data: List of data rows
        max_rows: Maximum number of rows to return
    
    Returns:
        Sampled data list
    """
    if len(data) <= max_rows:
        return data
    
    # Take evenly distributed samples
    step = len(data) // max_rows
    return [data[i] for i in range(0, len(data), step)][:max_rows]


def detect_delimiter(file_content: str, possible_delimiters: list = None) -> str:
    """
    Detect the most likely delimiter in a CSV-like file.
    
    Args:
        file_content: Sample content from the file
        possible_delimiters: List of delimiters to test
    
    Returns:
        Most likely delimiter character
    """
    if possible_delimiters is None:
        possible_delimiters = [',', ';', '\t', '|']
    
    lines = file_content.split('\n')[:5]  # Check first 5 lines
    delimiter_scores = {}
    
    for delimiter in possible_delimiters:
        scores = []
        for line in lines:
            if line.strip():
                scores.append(line.count(delimiter))
        
        if scores:
            # Consistent delimiter usage across lines gets higher score
            avg_score = sum(scores) / len(scores)
            consistency = 1 - (max(scores) - min(scores)) / (max(scores) + 1)
            delimiter_scores[delimiter] = avg_score * consistency
    
    if delimiter_scores:
        return max(delimiter_scores, key=delimiter_scores.get)
    
    return ','  # Default to comma
