# Upload & Visualize - CSV Data Insights Platform

Transform CSV uploads into instant data insights with intelligent type detection and interactive visualizations.

## 🎯 Project Overview

A full-stack web application that allows users to:
- **Upload CSV files** with drag-and-drop interface
- **Instant analysis** with smart column type detection
- **Interactive charts** (bar, line, scatter, histogram)
- **Data filtering** and grouping capabilities
- **Shareable links** for charts and insights

## 🚀 Current Status: Week 1 Complete

✅ **Backend Foundations (Week 1)**
- FastAPI server with file upload
- Intelligent type inference engine
- Schema analysis and statistics
- SQLite metadata storage
- Comprehensive error handling

🔄 **Next: Week 2 - Query Engine + Frontend**
- Data filtering and aggregation API
- React frontend with Chart.js
- End-to-end visualization workflow

## 🛠 Technology Stack

**Backend:**
- Python 3.13 + FastAPI
- Pandas for data processing
- SQLite for metadata
- Pydantic for data validation

**Frontend (Planned):**
- React + TypeScript
- Chart.js for visualizations
- Modern responsive design

**Deployment (Planned):**
- Vercel (Frontend)
- Railway/Render (Backend)

## 🏃‍♂️ Quick Start

### Prerequisites
- Python 3.8+
- Git

### Setup
```bash
# Clone repository
git clone https://github.com/yourusername/upload-visualize.git
cd upload-visualize/backend

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start development server
python main.py
```

**API Available at:** `http://localhost:8000`
**Documentation:** `http://localhost:8000/docs`

## 📊 Demo

**Test with sample data:**
```bash
# Upload CSV
curl -X POST "http://localhost:8000/upload" \
     -F "file=@sample_data/sales_sample.csv"

# Get schema analysis
curl -X GET "http://localhost:8000/schema/{dataset_id}"
```

**Sample Results:**
- **Type Detection**: Date, Numeric ($4.99-$1,299.99), Categorical
- **Statistics**: Mean revenue $237.64, 11 Electronics products
- **Data Quality**: 0% nulls, balanced customer types

## 🎯 Roadmap (4-Week Plan)

- [x] **Week 1**: Backend foundations with type inference
- [ ] **Week 2**: Query engine + React frontend  
- [ ] **Week 3**: UX polish + chart persistence
- [ ] **Week 4**: Production deployment + Excel support

## 🤝 Contributing

This is a learning project following a structured 4-week roadmap. See `upload_visualize_roadmap.md` for detailed implementation plan.

## 📝 License

MIT License - feel free to learn from and adapt this code.

---

**Built as part of a full-stack learning journey** 🚀
