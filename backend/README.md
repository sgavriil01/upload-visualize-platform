# Upload & Visualize Backend

A FastAPI-based backend for CSV data upload, analysis, and visualization.

## Features

- **File Upload**: Secure CSV upload with validation
- **Type Inference**: Intelligent detection of column types (numeric, categorical, datetime, boolean)
- **Statistical Analysis**: Automatic generation of column statistics and data quality warnings
- **Schema API**: RESTful endpoints for data exploration
- **Database Integration**: SQLite for metadata storage, DuckDB for query processing

## Quick Start

### Prerequisites

- Python 3.8 or later
- pip package manager

### Setup

1. **Run the setup script:**
   ```bash
   ./setup.sh
   ```

2. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Start the development server:**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000` with interactive documentation at `http://localhost:8000/docs`.

### Manual Setup (Alternative)

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p uploads data logs sample_data

# Start server
python main.py
```

## API Endpoints

### Core Endpoints

- `GET /` - Health check
- `GET /health` - Detailed health information
- `POST /upload` - Upload CSV file
- `GET /schema/{dataset_id}` - Get column analysis and statistics

### Example Usage

1. **Upload a file:**
   ```bash
   curl -X POST "http://localhost:8000/upload" \
        -H "accept: application/json" \
        -H "Content-Type: multipart/form-data" \
        -F "file=@sample_data/sales_sample.csv"
   ```

2. **Get schema analysis:**
   ```bash
   curl -X GET "http://localhost:8000/schema/{dataset_id}" \
        -H "accept: application/json"
   ```

## Configuration

Environment variables can be set in `.env` file:

```env
PORT=8000
HOST=127.0.0.1
MAX_FILE_SIZE_MB=50
UPLOAD_DIR=./uploads
DATABASE_PATH=./data/datasets.db
CORS_ORIGINS=http://localhost:3000
LOG_LEVEL=INFO
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── models.py          # Pydantic models
│   ├── database.py        # Database operations
│   ├── type_inference.py  # Column type detection
│   └── utils.py           # Utility functions
├── uploads/               # Uploaded files
├── data/                  # Database files
├── sample_data/           # Test CSV files
├── main.py               # FastAPI application
├── requirements.txt      # Python dependencies
├── .env                  # Environment configuration
└── setup.sh             # Development setup script
```

## Development

### Testing

Test the upload endpoint with the provided sample data:

```bash
# Test with sales data
curl -X POST "http://localhost:8000/upload" \
     -F "file=@sample_data/sales_sample.csv"
```

### Adding New Features

1. **Models**: Add new Pydantic models in `app/models.py`
2. **Endpoints**: Add new routes in `main.py`
3. **Business Logic**: Add processing logic in appropriate modules

### Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and returns
- Add docstrings for public functions and classes

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure virtual environment is activated
2. **Port Already in Use**: Change PORT in `.env` file
3. **Permission Errors**: Ensure upload directory is writable

### Logs

Check logs for detailed error information:
- Application logs: Console output
- Error details: Check FastAPI error responses

## Next Steps

This backend is designed for Week 1 of the project roadmap. Upcoming features:

- Query engine for data filtering and aggregation
- Chart configuration endpoints
- DuckDB integration for fast queries
- Advanced type inference improvements

## License

MIT License - see LICENSE file for details
