import json
import os
import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages dataset metadata and simple storage operations."""
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = os.getenv("DATABASE_PATH", "./data/datasets.db")
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize the SQLite database with required tables."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS datasets (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    row_count INTEGER NOT NULL,
                    column_count INTEGER NOT NULL,
                    file_size_mb REAL NOT NULL,
                    upload_timestamp TEXT NOT NULL,
                    metadata TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS charts (
                    id TEXT PRIMARY KEY,
                    dataset_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    chart_type TEXT NOT NULL,
                    configuration TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (dataset_id) REFERENCES datasets (id)
                )
            """)
            
            conn.commit()
    
    def store_dataset_metadata(self, dataset_id: str, metadata: Dict[str, Any]) -> bool:
        """Store dataset metadata in the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO datasets 
                    (id, filename, file_path, row_count, column_count, file_size_mb, upload_timestamp, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    dataset_id,
                    metadata["filename"],
                    metadata["file_path"],
                    metadata["row_count"],
                    metadata["column_count"],
                    metadata["file_size_mb"],
                    metadata["upload_timestamp"],
                    json.dumps(metadata)
                ))
                conn.commit()
            
            logger.info(f"Stored metadata for dataset {dataset_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing dataset metadata: {str(e)}")
            return False
    
    def get_dataset_metadata(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve dataset metadata from the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(
                    "SELECT * FROM datasets WHERE id = ?", 
                    (dataset_id,)
                )
                row = cursor.fetchone()
                
                if row:
                    metadata = json.loads(row["metadata"])
                    return metadata
                    
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving dataset metadata: {str(e)}")
            return None
    
    def list_datasets(self, limit: int = 100) -> list:
        """List all datasets with basic information."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT id, filename, row_count, column_count, upload_timestamp 
                    FROM datasets 
                    ORDER BY upload_timestamp DESC 
                    LIMIT ?
                """, (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Error listing datasets: {str(e)}")
            return []
    
    def delete_dataset(self, dataset_id: str) -> bool:
        """Delete a dataset and its associated data."""
        try:
            # Get file path before deletion
            metadata = self.get_dataset_metadata(dataset_id)
            if metadata and "file_path" in metadata:
                file_path = Path(metadata["file_path"])
                if file_path.exists():
                    file_path.unlink()
            
            with sqlite3.connect(self.db_path) as conn:
                # Delete charts first (foreign key constraint)
                conn.execute("DELETE FROM charts WHERE dataset_id = ?", (dataset_id,))
                # Delete dataset
                conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
                conn.commit()
            
            logger.info(f"Deleted dataset {dataset_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting dataset: {str(e)}")
            return False
    
    def store_chart(self, chart_data: Dict[str, Any]) -> bool:
        """Store chart configuration."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO charts 
                    (id, dataset_id, title, chart_type, configuration, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    chart_data["chart_id"],
                    chart_data["dataset_id"],
                    chart_data["title"],
                    chart_data["chart_type"],
                    json.dumps(chart_data["configuration"]),
                    chart_data["created_at"]
                ))
                conn.commit()
            
            logger.info(f"Stored chart {chart_data['chart_id']}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing chart: {str(e)}")
            return False
    
    def get_chart(self, chart_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve chart configuration."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(
                    "SELECT * FROM charts WHERE id = ?", 
                    (chart_id,)
                )
                row = cursor.fetchone()
                
                if row:
                    return {
                        "chart_id": row["id"],
                        "dataset_id": row["dataset_id"],
                        "title": row["title"],
                        "chart_type": row["chart_type"],
                        "configuration": json.loads(row["configuration"]),
                        "created_at": row["created_at"]
                    }
                    
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving chart: {str(e)}")
            return None
