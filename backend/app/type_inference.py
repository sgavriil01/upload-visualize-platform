import pandas as pd
import numpy as np
from datetime import datetime
from dateutil import parser as date_parser
import re
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class TypeInferenceEngine:
    """Intelligent type inference and statistical analysis for CSV data."""
    
    def __init__(self):
        # Common date patterns for detection
        self.date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
            r'\d{4}/\d{2}/\d{2}',  # YYYY/MM/DD
        ]
        
        # Boolean value mappings
        self.boolean_mappings = {
            'true': True, 'false': False,
            'yes': True, 'no': False,
            'y': True, 'n': False,
            '1': True, '0': False,
            'on': True, 'off': False
        }
    
    def analyze_dataset(self, file_path: str, sample_size: int = 1000) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of a CSV dataset.
        
        Args:
            file_path: Path to the CSV file
            sample_size: Number of rows to sample for type inference
        
        Returns:
            Dictionary containing column analysis and sample data
        """
        try:
            # Load the dataset
            df = pd.read_csv(file_path)
            total_rows = len(df)
            
            # Sample data for type inference if dataset is large
            if total_rows > sample_size:
                sample_df = df.sample(n=sample_size, random_state=42)
            else:
                sample_df = df.copy()
            
            # Analyze each column
            columns_analysis = []
            for column in df.columns:
                column_info = self._analyze_column(df[column], sample_df[column])
                columns_analysis.append(column_info)
            
            # Prepare sample data for preview (first 100 rows)
            preview_rows = min(100, total_rows)
            sample_data = df.head(preview_rows).to_dict('records')
            
            # Clean sample data (convert NaN to None for JSON serialization)
            sample_data = self._clean_sample_data(sample_data)
            
            return {
                "columns": columns_analysis,
                "total_rows": total_rows,
                "sample_data": sample_data
            }
            
        except Exception as e:
            logger.error(f"Error analyzing dataset: {str(e)}")
            raise
    
    def _analyze_column(self, full_column: pd.Series, sample_column: pd.Series) -> Dict[str, Any]:
        """Analyze a single column for type and statistics."""
        column_name = full_column.name
        
        # Basic statistics
        total_count = len(full_column)
        null_count = full_column.isnull().sum()
        non_null_count = total_count - null_count
        unique_count = full_column.nunique()
        
        # Get non-null sample values for type inference
        non_null_sample = sample_column.dropna()
        
        if len(non_null_sample) == 0:
            # All null column
            return self._create_column_info(
                name=column_name,
                inferred_type="categorical",
                null_count=null_count,
                unique_count=0,
                sample_values=[],
                warnings=["Column contains only null values"]
            )
        
        # Sample values for display
        sample_values = non_null_sample.head(5).tolist()
        
        # Infer type based on sample data
        type_result = self._infer_column_type(non_null_sample)
        inferred_type = type_result["type"]
        warnings = type_result["warnings"]
        
        # Generate type-specific statistics
        stats = self._generate_column_statistics(full_column, inferred_type)
        
        # Additional warnings
        if null_count / total_count > 0.3:
            warnings.append(f"High null percentage ({null_count/total_count:.1%})")
        
        if inferred_type == "categorical" and unique_count > 100:
            warnings.append(f"High cardinality ({unique_count} unique values)")
        
        return self._create_column_info(
            name=column_name,
            inferred_type=inferred_type,
            null_count=null_count,
            unique_count=unique_count,
            sample_values=sample_values,
            warnings=warnings,
            **stats
        )
    
    def _infer_column_type(self, series: pd.Series) -> Dict[str, Any]:
        """Infer the type of a pandas Series."""
        warnings = []
        
        # Convert to string for pattern matching
        str_series = series.astype(str).str.strip().str.lower()
        
        # Test for boolean first
        boolean_match_rate = self._test_boolean_type(str_series)
        if boolean_match_rate > 0.8:
            return {"type": "boolean", "warnings": warnings}
        
        # Test for numeric before datetime (numbers might be mistaken for timestamps)
        numeric_result = self._test_numeric_type(series)
        if numeric_result["match_rate"] > 0.8:
            if numeric_result["match_rate"] < 1.0:
                warnings.append("Some values couldn't be parsed as numbers")
            return {"type": "numeric", "warnings": warnings}
        
        # Test for datetime
        datetime_result = self._test_datetime_type(series)
        if datetime_result["match_rate"] > 0.8:
            if datetime_result["match_rate"] < 1.0:
                warnings.append("Some datetime values couldn't be parsed")
            return {"type": "datetime", "warnings": warnings}
        
        # Default to categorical
        return {"type": "categorical", "warnings": warnings}
    
    def _test_boolean_type(self, str_series: pd.Series) -> float:
        """Test if series contains boolean values."""
        boolean_values = set(self.boolean_mappings.keys())
        matches = str_series.isin(boolean_values).sum()
        return matches / len(str_series)
    
    def _test_datetime_type(self, series: pd.Series) -> Dict[str, Any]:
        """Test if series contains datetime values."""
        successful_parses = 0
        total_values = len(series)
        
        for value in series.head(min(100, total_values)):
            try:
                # Try pandas datetime parsing first
                pd.to_datetime(value)
                successful_parses += 1
            except:
                try:
                    # Try dateutil parser as fallback
                    date_parser.parse(str(value))
                    successful_parses += 1
                except:
                    pass
        
        match_rate = successful_parses / min(100, total_values)
        return {"match_rate": match_rate}
    
    def _test_numeric_type(self, series: pd.Series) -> Dict[str, Any]:
        """Test if series contains numeric values."""
        # Try to convert to numeric
        numeric_series = pd.to_numeric(series, errors='coerce')
        non_null_count = series.notna().sum()
        successful_conversions = numeric_series.notna().sum()
        
        if non_null_count == 0:
            return {"match_rate": 0}
        
        match_rate = successful_conversions / non_null_count
        return {"match_rate": match_rate}
    
    def _generate_column_statistics(self, series: pd.Series, column_type: str) -> Dict[str, Any]:
        """Generate type-specific statistics for a column."""
        stats = {}
        
        if column_type == "numeric":
            try:
                numeric_series = pd.to_numeric(series, errors='coerce')
                stats.update({
                    "min_value": float(numeric_series.min()) if not pd.isna(numeric_series.min()) else None,
                    "max_value": float(numeric_series.max()) if not pd.isna(numeric_series.max()) else None,
                    "mean": float(numeric_series.mean()) if not pd.isna(numeric_series.mean()) else None,
                    "median": float(numeric_series.median()) if not pd.isna(numeric_series.median()) else None,
                    "std_dev": float(numeric_series.std()) if not pd.isna(numeric_series.std()) else None,
                })
            except Exception as e:
                logger.warning(f"Error calculating numeric stats: {str(e)}")
        
        elif column_type == "categorical":
            try:
                value_counts = series.value_counts().head(10)
                stats["top_values"] = value_counts.to_dict()
            except Exception as e:
                logger.warning(f"Error calculating categorical stats: {str(e)}")
        
        elif column_type == "datetime":
            try:
                datetime_series = pd.to_datetime(series, errors='coerce')
                stats.update({
                    "min_date": datetime_series.min().isoformat() if not pd.isna(datetime_series.min()) else None,
                    "max_date": datetime_series.max().isoformat() if not pd.isna(datetime_series.max()) else None,
                    "date_format": "ISO" if any(str(val).count('-') == 2 for val in series.dropna().head()) else "Mixed"
                })
            except Exception as e:
                logger.warning(f"Error calculating datetime stats: {str(e)}")
        
        return stats
    
    def _create_column_info(self, name: str, inferred_type: str, null_count: int, 
                          unique_count: int, sample_values: List[Any], 
                          warnings: List[str], **kwargs) -> Dict[str, Any]:
        """Create a standardized column information dictionary."""
        return {
            "name": name,
            "type": inferred_type,
            "null_count": null_count,
            "unique_count": unique_count,
            "sample_values": sample_values,
            "warnings": warnings,
            **kwargs
        }
    
    def _clean_sample_data(self, sample_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean sample data for JSON serialization."""
        cleaned_data = []
        for row in sample_data:
            cleaned_row = {}
            for key, value in row.items():
                if pd.isna(value):
                    cleaned_row[key] = None
                elif isinstance(value, (np.integer, np.floating)):
                    cleaned_row[key] = float(value) if isinstance(value, np.floating) else int(value)
                else:
                    cleaned_row[key] = value
            cleaned_data.append(cleaned_row)
        return cleaned_data
