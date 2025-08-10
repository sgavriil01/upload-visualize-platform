# Upload & Visualize Web App - Complete Roadmap

## 0) One-Paragraph Overview

This app transforms CSV uploads into instant data insights. Users drag-drop a CSV file and within seconds see auto-detected column types, quick statistics, and suggested visualizations. They can filter, group, and aggregate data with simple controls, then generate line charts, bar charts, scatter plots, and histograms. The "wow" moments: upload a sales dataset and instantly see revenue trends by month, or upload survey data and immediately spot patterns across demographics. Saved charts get shareable links for presentations or reports.

---

## 1) Assumptions, Non-goals, and Risks

### Assumptions
- Users primarily work with business/research datasets (sales, surveys, logs)
- Most files are ≤ 10MB with ≤ 100k rows initially
- Basic CSV format compliance (comma-separated, headers in row 1)
- Users want quick insights, not deep statistical analysis
- Desktop-first experience (mobile responsive but not optimized)

### Non-goals (MVP)
- Real-time collaboration or multi-user editing
- Advanced analytics (ML, forecasting, statistical tests)
- Complex data joins or multi-dataset analysis
- Custom chart styling beyond basic themes
- User authentication or accounts (anonymous uploads only)
- Data streaming or live updates

### Top Risks & Mitigations
**Time Risk**: Feature creep or over-engineering
- *Mitigation*: Strict weekly acceptance criteria, MVP-first mindset

**Performance Risk**: Large files crashing browser/server
- *Mitigation*: Hard limits (50MB, 500k rows), client-side validation, server timeouts

**Data Quality Risk**: Messy real-world CSVs breaking type inference
- *Mitigation*: Robust parsing with fallbacks, clear error messages, manual override options

**Deployment Risk**: Never deployed a full-stack app before
- *Mitigation*: Choose beginner-friendly platforms, deploy early and often

---

## 2) Architecture at a Glance

### System Diagram
```
[Browser] --upload--> [FastAPI Backend] --store--> [Local Files + DuckDB]
    |                        |                           |
    |<--chart data------ [Query Engine] <--SQL------- [Schema Inference]
    |
[React Frontend] --API calls--> [Chart.js Renderer]
```

### Data Flow
1. Upload CSV → File validation → Store to `/tmp/uploads/{uuid}.csv`
2. Create DuckDB table → Run type inference → Store schema metadata
3. User selects X/Y/filters → Build SQL query → Execute on DuckDB
4. Return JSON results → Render chart → Optionally save chart config

### API Endpoints
- `POST /upload` - Accept CSV, return dataset_id
- `GET /schema/{dataset_id}` - Column types, stats, warnings
- `POST /query` - Execute filtered/grouped query, return chart data
- `POST /charts` - Save chart configuration
- `GET /charts/{chart_id}` - Load saved chart
- `GET /preview/{dataset_id}` - First 100 rows for data preview

### Data Models (High Level)
**Dataset**: id, filename, upload_timestamp, row_count, column_count, file_path, schema_json
**Chart**: id, dataset_id, chart_type, x_column, y_column, filters, aggregations, created_at
**Column Profile**: name, inferred_type, null_count, unique_count, sample_values, warnings

---

## 3) Success Criteria & Performance Budgets

### Objective Goals
- **Upload Speed**: Files ≤ 50MB process in under 10 seconds
- **Query Performance**: P95 response time < 300ms for 100k rows
- **Type Inference Accuracy**: ≥ 90% correct on common business datasets
- **Chart Rendering**: Display charts with 10k+ points smoothly
- **Error Handling**: Graceful failures with actionable error messages

### Limits & Constraints
- **File Size**: 50MB hard limit (client + server validation)
- **Row Count**: 500k rows maximum, sample to 100k for preview
- **Column Count**: 200 columns maximum
- **Categorical Cardinality**: Show top 20 values, group rest as "Other"
- **Query Timeout**: 30 seconds server-side timeout

### Sampling Strategy
- Files > 100k rows: Sample every Nth row for preview table
- Charts with > 10k points: Intelligent sampling based on chart type
- Large categorical columns: Top-K by frequency + "Other" bucket

---

## 4) Week-by-Week Plan

## Week 1: Backend Foundations
**Theme**: Robust upload pipeline and type inference engine

### Goals
- CSV upload with validation working end-to-end
- DuckDB integration storing uploaded data
- Smart type inference with basic statistics
- Local development environment optimized

### Daily Tasks

**Monday**
- [ ] Set up Python virtual environment and FastAPI project structure
- [ ] Implement basic `/upload` endpoint with file size validation
- [ ] Create DuckDB connection and basic table creation logic
- [ ] Test with sample CSV files (sales data, survey data)

**Tuesday**
- [ ] Build robust CSV parsing with error handling for malformed files
- [ ] Implement file storage system (`/tmp/uploads/` with UUID naming)
- [ ] Create dataset metadata storage (JSON files or simple SQLite)
- [ ] Add logging and basic error responses

**Wednesday**
- [ ] Develop type inference algorithm (datetime, numeric, categorical)
- [ ] Generate column statistics (nulls, uniques, min/max, percentiles)
- [ ] Create `/schema/{dataset_id}` endpoint returning analysis results
- [ ] Test inference accuracy on different dataset types

**Thursday**
- [ ] Add data quality warnings (high null rates, mixed types, encoding issues)
- [ ] Implement preview sampling for large files
- [ ] Create development scripts (start server, test uploads, reset data)
- [ ] Set up .env file with configuration variables

**Friday**
- [ ] End-to-end testing with various CSV formats and edge cases
- [ ] Performance testing with files up to 50MB
- [ ] Documentation for API endpoints and local development
- [ ] Prepare demo: upload → schema inference → statistics display

### Acceptance Criteria
- Can upload 10MB CSV and get schema analysis in < 5 seconds
- Type inference works correctly on 5+ different dataset types
- Clear error messages for invalid files, size limits, parsing failures
- Local development environment starts with single command

### Demo Deliverable
Screen recording: Drag-drop CSV → instant column analysis with types and stats

---

## Week 2: Query Engine + Minimal UI
**Theme**: Interactive data exploration with basic charting

### Goals
- Flexible query API supporting filters, grouping, aggregations
- React frontend with upload and basic chart generation
- End-to-end data flow from upload to visualization

### Daily Tasks

**Monday**
- [ ] Design `/query` endpoint accepting filters, group_by, aggregations
- [ ] Implement SQL query builder for DuckDB with parameterization
- [ ] Create standardized JSON response format for chart libraries
- [ ] Test query API with Postman/curl on uploaded datasets

**Tuesday**
- [ ] Set up React project with TypeScript and Chart.js
- [ ] Create file upload component with drag-drop UI
- [ ] Implement API client for backend communication
- [ ] Build dataset selection and column browsing interface

**Wednesday**
- [ ] Create chart configuration UI (X-axis, Y-axis, chart type selectors)
- [ ] Implement basic filtering controls (text search, numeric ranges)
- [ ] Add loading states and error handling for API calls
- [ ] Connect first chart type (bar chart) end-to-end

**Thursday**
- [ ] Add remaining chart types (line, scatter, histogram)
- [ ] Implement group-by functionality with aggregation options
- [ ] Create data preview table showing first 100 rows
- [ ] Add responsive design for mobile compatibility

**Friday**
- [ ] Integration testing: upload different CSV types and create various charts
- [ ] UI polish: consistent styling, proper spacing, intuitive controls
- [ ] Performance optimization: debounce API calls, cache responses
- [ ] Prepare demo workflow covering complete user journey

### Acceptance Criteria
- Can upload CSV and immediately create bar/line/scatter chart
- Filters work correctly (text contains, numeric ranges, date ranges)
- Group-by with sum/count/average aggregations functional
- UI is intuitive for non-technical users
- Charts render smoothly with up to 10k data points

### Demo Deliverable
End-to-end video: Upload sales CSV → filter by date range → group by category → bar chart

---

## Week 3: UX Polish + Persistence
**Theme**: Professional user experience with chart saving and sharing

### Goals
- Persistent chart storage with shareable links
- Enhanced data exploration with export capabilities
- Production-ready error states and user guidance

### Daily Tasks

**Monday**
- [ ] Implement chart saving: POST `/charts` endpoint with unique IDs
- [ ] Create chart loading: GET `/charts/{id}` with configuration restoration
- [ ] Add "Save Chart" and "Load Chart" UI components
- [ ] Test chart persistence across browser sessions

**Tuesday**
- [ ] Build shareable chart links with public access (no auth required)
- [ ] Create chart gallery/list view for recent charts
- [ ] Implement CSV export functionality for filtered/grouped results
- [ ] Add chart embedding options (iframe code generation)

**Wednesday**
- [ ] Design comprehensive empty states (no data uploaded, no charts created)
- [ ] Implement detailed error states with recovery suggestions
- [ ] Add contextual help tooltips and onboarding hints
- [ ] Create sample dataset gallery for new users to explore

**Thursday**
- [ ] Build loading spinners and progress indicators for all async operations
- [ ] Add data validation warnings in UI (missing values, data quality issues)
- [ ] Implement chart title editing and basic customization options
- [ ] Create keyboard navigation support for accessibility

**Friday**
- [ ] User testing with 3-5 non-technical users, gather feedback
- [ ] UI refinements based on testing: clearer labels, better error messages
- [ ] Performance optimization: lazy loading, request caching
- [ ] Comprehensive manual testing checklist completion

### Acceptance Criteria
- Charts can be saved and loaded via shareable URLs
- Professional-looking interface with consistent design system
- Clear guidance for users at every step of the workflow
- CSV export works correctly with applied filters and groupings
- Excellent performance even on slower connections

### Demo Deliverable
Professional demo: Upload → explore → save chart → share link → recipient views chart

---

## Week 4: Deploy + Polish
**Theme**: Public deployment and final optimizations

### Goals
- Live production deployment accessible to public
- Basic analytics and monitoring
- Excel support and final feature additions

### Daily Tasks

**Monday**
- [ ] Set up Vercel/Netlify deployment for React frontend
- [ ] Configure build process and environment variables
- [ ] Deploy backend to Render/Railway/Fly.io
- [ ] Test production deployment with SSL and custom domain

**Tuesday**
- [ ] Implement basic analytics tracking (page views, uploads, chart creations)
- [ ] Add health check endpoints and basic monitoring
- [ ] Set up error tracking and logging aggregation
- [ ] Configure automatic deployments from Git

**Wednesday**
- [ ] Add Excel (.xlsx) file support using appropriate parsing library
- [ ] Implement multi-sheet Excel handling (user selects sheet)
- [ ] Add file format auto-detection and conversion
- [ ] Test Excel support with various business spreadsheets

**Thursday**
- [ ] Performance optimizations: gzip compression, CDN setup, caching headers
- [ ] Security hardening: rate limiting, input sanitization, CORS configuration
- [ ] SEO optimization: meta tags, sitemap, structured data
- [ ] Final UI polish and bug fixes based on production testing

**Friday**
- [ ] Create comprehensive demo script for presentations
- [ ] Record professional demo video for LinkedIn/portfolio
- [ ] Write LinkedIn post with technical highlights
- [ ] Documentation: README, API docs, deployment guide

### Acceptance Criteria
- Application is publicly accessible with custom domain
- Both CSV and Excel uploads work reliably in production
- Basic analytics show user engagement metrics
- Performance meets all defined budget targets
- Professional demo ready for sharing

### Demo Deliverable
LinkedIn-ready video showcasing full application capabilities with real datasets

---

## 5) Detailed API Contracts

### POST /upload
**Request**: Multipart form with CSV/Excel file
```json
{
  "file": "binary_data",
  "filename": "sales_data.csv"
}
```

**Response** (Success 201):
```json
{
  "dataset_id": "uuid-string",
  "filename": "sales_data.csv",
  "row_count": 15000,
  "column_count": 8,
  "file_size_mb": 2.3,
  "upload_timestamp": "2025-01-15T10:30:00Z"
}
```

**Errors**:
- 400: File too large, invalid format, parsing errors
- 413: File exceeds 50MB limit
- 429: Too many uploads per IP

### GET /schema/{dataset_id}
**Response** (200):
```json
{
  "dataset_id": "uuid-string",
  "columns": [
    {
      "name": "revenue",
      "type": "numeric",
      "null_count": 12,
      "unique_count": 8500,
      "min": 0,
      "max": 50000,
      "mean": 1250.5,
      "warnings": []
    }
  ],
  "total_rows": 15000,
  "sample_data": [...]
}
```

### POST /query
**Request**:
```json
{
  "dataset_id": "uuid-string",
  "x_column": "date",
  "y_column": "revenue",
  "aggregation": "sum",
  "group_by": "category",
  "filters": [
    {"column": "date", "operator": ">=", "value": "2024-01-01"},
    {"column": "status", "operator": "in", "value": ["active", "pending"]}
  ],
  "limit": 1000,
  "order_by": "x_asc"
}
```

**Response** (200):
```json
{
  "data": [
    {"x": "2024-01-01", "y": 15000, "group": "electronics"},
    {"x": "2024-01-02", "y": 12000, "group": "electronics"}
  ],
  "metadata": {
    "total_rows": 150,
    "query_time_ms": 45,
    "truncated": false
  }
}
```

### POST /charts & GET /charts/{chart_id}
**Chart Configuration**:
```json
{
  "chart_id": "uuid-string",
  "dataset_id": "uuid-string", 
  "title": "Revenue by Category",
  "chart_type": "bar",
  "configuration": {
    "x_column": "category",
    "y_column": "revenue",
    "aggregation": "sum",
    "filters": [...],
    "group_by": null
  },
  "created_at": "2025-01-15T10:30:00Z"
}
```

---

## 6) Type Inference & Profiling Spec

### Type Inference Rules (Priority Order)
1. **Datetime**: Matches ISO formats, common patterns (MM/DD/YYYY, DD-MM-YYYY)
2. **Numeric**: Pure numbers (int/float), handles currency symbols, percentages
3. **Boolean**: true/false, yes/no, 0/1, Y/N (case insensitive)
4. **Categorical**: Everything else, with cardinality analysis

### Detection Logic
- Sample first 1000 non-null values for type determination
- Require ≥ 80% values matching pattern for type assignment
- Fall back to categorical if mixed types detected
- Handle common edge cases: leading zeros, scientific notation, null representations

### Column Statistics
**Numeric Columns**:
- min, max, mean, median, std_dev
- percentiles: p25, p75, p95
- null_count, zero_count

**Categorical Columns**:
- unique_count, null_count
- top_10_values with frequencies
- cardinality_warning if > 100 unique values

**Datetime Columns**:
- min_date, max_date, date_range
- common_format detected
- invalid_date_count

### Warning Generation
- "High null percentage (35%) in column 'phone_number'"
- "Mixed data types detected in 'amount' - treating as categorical"
- "Large number of unique values (450) in 'description' - consider filtering"
- "Potential PII detected in column names"

---

## 7) Charting Logic and Recommendations

### Chart Type Recommendations
**Numeric vs Numeric**: Scatter plot (default), Line chart if time-series
**Categorical vs Numeric**: Bar chart (default), Box plot for distributions
**Single Numeric**: Histogram (default), Box plot summary
**Single Categorical**: Bar chart of counts
**Time vs Numeric**: Line chart (default), Area chart for cumulative

### Split-By (Group By) Logic
- Maximum 10 groups shown, combine rest into "Other"
- Sort groups by aggregate value (descending)
- Use distinct colors for up to 8 groups, patterns for more
- Legend automatically positioned based on group count

### Large Cardinality Handling
- **Categorical X-axis**: Show top 20 by frequency, group rest as "Other"
- **Too many groups**: Limit to top 10, show "X more groups not displayed"
- **Dense scatter plots**: Apply intelligent sampling, show sample size badge

### Truncation Rules
- **Charts > 10k points**: Sample to 5k points with representative distribution
- **Time series**: Preserve temporal structure, sample within time buckets
- **Grouped data**: Maintain proportional representation across groups
- Display badges: "Showing 5,000 of 50,000 points" with option to export full data

---

## 8) Security & Privacy (MVP)

### File Security
- **Allowlist**: Only .csv, .xlsx, .xls extensions accepted
- **Content validation**: MIME type checking, file header inspection
- **Size limits**: 50MB hard limit with client and server validation
- **Malicious content**: Basic scanning for executable content, scripts

### Data Privacy
- **PII disclaimer**: Clear warning about not uploading sensitive personal data
- **Auto-deletion**: Files and datasets deleted after 30 days automatically
- **No user accounts**: Anonymous uploads only, no personal data collection
- **Temporary storage**: All files stored in `/tmp` with regular cleanup

### Rate Limiting & Abuse Prevention
- **Upload limits**: 10 files per IP per hour
- **API rate limits**: 100 requests per IP per minute
- **File validation**: Reject files with suspicious patterns or content
- **Resource limits**: CPU timeout (30s), memory limits per request

### Deployment Security
- **Environment variables**: All secrets in environment, never in code
- **HTTPS only**: Force SSL redirect, HSTS headers
- **CORS policy**: Restrict to known frontend domains
- **Input sanitization**: Validate all user inputs, parameterized queries

---

## 9) Testing & Quality

### Unit Testing Priority
**Backend (Python)**:
- Type inference accuracy across different data types
- CSV parsing edge cases (malformed files, encoding issues)
- Query builder SQL generation and parameterization
- File validation and security checks

**Frontend (React)**:
- Chart configuration state management
- API error handling and retry logic
- File upload validation and progress tracking
- Chart rendering with edge case data

### Integration Testing
- End-to-end upload → schema → query → chart workflow
- Chart saving and loading with various configurations
- Large file handling and performance under load
- Cross-browser compatibility (Chrome, Firefox, Safari)

### Manual Testing Checklist
**Before Each Deploy**:
- [ ] Upload CSV with various data types and sizes
- [ ] Create all chart types with different data configurations
- [ ] Test filter combinations and edge cases
- [ ] Verify chart saving and sharing links work
- [ ] Check error states and recovery paths
- [ ] Test on mobile device and different screen sizes

### Accessibility Basics
- Semantic HTML structure with proper headings
- Keyboard navigation for all interactive elements
- Alt text for charts and visualizations
- Color contrast ratio ≥ 4.5:1 for text
- Screen reader compatible form labels and instructions

---

## 10) Deployment Playbook

### Frontend Deployment (Vercel)
1. **Repository Setup**: Push React code to GitHub repository
2. **Vercel Connection**: Import project in Vercel dashboard
3. **Build Configuration**:
   - Framework: Create React App
   - Build command: `npm run build`
   - Output directory: `build`
4. **Environment Variables**: Set `REACT_APP_API_URL` to backend URL
5. **Custom Domain**: Configure DNS and SSL certificate
6. **Deployment**: Automatic on git push to main branch

### Backend Deployment (Railway/Render)
1. **Platform Setup**: Create account on Railway or Render
2. **Repository Connection**: Link GitHub repository
3. **Service Configuration**:
   - Language: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. **Environment Variables**:
   - `DATABASE_URL` (if using hosted Postgres)
   - `UPLOAD_DIR` for file storage
   - `CORS_ORIGINS` for frontend domain
5. **Health Checks**: Configure `/health` endpoint monitoring

### Environment Variables
**Backend**:
```
PORT=8000
CORS_ORIGINS=https://yourapp.vercel.app
MAX_FILE_SIZE_MB=50
DATABASE_URL=postgresql://... (if using hosted DB)
```

**Frontend**:
```
REACT_APP_API_URL=https://your-backend.railway.app
```

### Rollback Plan
1. **Frontend**: Revert to previous deployment in Vercel dashboard
2. **Backend**: Redeploy from previous Git commit or use platform rollback
3. **Database**: Keep migrations backward-compatible, avoid destructive changes
4. **Monitoring**: Set up alerts for error rates, response times

---

## 11) Stretch Goals (Time-Boxed)

### Excel Enhancements (4 hours max)
- **Multi-sheet support**: Let users select which sheet to analyze
- **Formula evaluation**: Basic support for calculated columns
- **Formatting preservation**: Maintain number formatting and data types

### Advanced Features (8 hours max)
- **Computed columns**: Simple expressions like `revenue_per_unit = revenue / quantity`
- **Chart templates**: Pre-configured chart types for common use cases
- **Map visualizations**: Geographic data plotting with simple coordinate support
- **Dashboard mode**: Multiple charts on single page with shared filters

### Performance Optimizations (6 hours max)
- **Background processing**: Queue large file uploads for async processing
- **Progress indicators**: Real-time upload and processing progress
- **Caching layer**: Redis for frequently accessed datasets
- **Database migration**: Move from DuckDB to hosted PostgreSQL for better performance

### User Experience (4 hours max)
- **Onboarding tour**: Interactive walkthrough for first-time users
- **Keyboard shortcuts**: Power-user features for faster navigation
- **Export options**: PDF chart export, PowerPoint slide generation
- **Collaboration**: Simple chart commenting and sharing improvements

---

## 12) Final Demo Script & LinkedIn Post

### 45-Second Demo Storyboard

**Scene 1 (0-10s): The Problem**
- Screen showing Excel spreadsheet with sales data
- Voiceover: "Tired of manual chart creation in Excel?"

**Scene 2 (10-20s): Upload & Instant Analysis**
- Drag CSV file to upload area
- Show instant schema detection with column types
- Quick stats appearing: 15,000 rows, 8 columns, data quality scores

**Scene 3 (20-35s): Chart Creation**
- Select Revenue (Y-axis) and Date (X-axis)
- Filter date range to last quarter
- Group by Product Category
- Watch bar chart animate into view

**Scene 4 (35-40s): Save & Share**
- Click "Save Chart" button
- Copy shareable link
- Show chart opening in new browser tab

**Scene 5 (40-45s): Final Impact**
- Quick montage of different chart types
- End with logo and "Built with Python + React"

### LinkedIn Post Template

🚀 **Just shipped my first full-stack data visualization app!**

In 4 weeks, I built an "Upload & Visualize" tool that transforms CSV uploads into instant insights:

• **Backend**: Python + FastAPI + DuckDB for lightning-fast queries
• **Frontend**: React + Chart.js for smooth, interactive charts  
• **Features**: Auto type detection, smart filtering, shareable chart links
• **Performance**: Handles 50MB files, sub-300ms query responses

The best part? Drag-drop a sales CSV and immediately see revenue trends, category breakdowns, and seasonal patterns. No more Excel chart frustration!

Try it live: [your-app-url.com]
Code on GitHub: [github-link]

#DataVisualization #FullStack #Python #React #WebDev

**[Include 4 screenshots: upload screen, chart creation, final visualization, sharing link]**

---

## Final Success Metrics

By the end of 4 weeks, you should have:

✅ **Functional MVP**: Complete upload-to-chart workflow working flawlessly  
✅ **Production deployment**: Live application accessible to anyone  
✅ **Professional demo**: LinkedIn-ready showcase of capabilities  
✅ **Technical foundation**: Scalable architecture ready for future enhancements  
✅ **Learning achievements**: Full-stack deployment experience gained  

**Time allocation**: ~120 hours total (30 hours/week), with built-in buffer for debugging and iteration.

This roadmap balances ambitious technical goals with realistic student constraints, ensuring you ship a professional-quality application while gaining valuable full-stack development experience.