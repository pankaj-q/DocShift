# DocuShift - Document Conversion Platform

A sleek, minimal document conversion platform with a black and white aesthetic.

## Features

- Convert between multiple document formats (PDF, DOCX, TXT, RTF, ODT, PNG, JPG)
- Drag and drop file upload
- Real-time conversion progress
- Conversion history
- Beautiful dark UI

## Tech Stack

- **Frontend**: React 18 + TypeScript + Vite
- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0 with async support

## Quick Start

### Option 1: Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# The app will be available at:
# - Frontend: http://localhost:5173
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

#### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create PostgreSQL database
# Run: createdb docushift

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/docushift"
export UPLOAD_DIR="./uploads"

# Run the server
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

## Supported Conversions

| From/To | PDF | DOCX | TXT | RTF | ODT | PNG | JPG |
|---------|-----|------|-----|-----|-----|-----|-----|
| PDF     | -   | ✓    | ✓   | ✓   | ✓   | ✓   | ✓   |
| DOCX    | ✓   | -    | ✓   | ✓   | ✓   | ✓   | ✓   |
| TXT     | ✓   | ✓    | -   | ✓   | ✓   |     |     |
| RTF     | ✓   | ✓    | ✓   | -   | ✓   |     |     |
| ODT     | ✓   | ✓    | ✓   | ✓   | -   |     |     |
| PNG     | ✓   |      |     |     |     | -   | ✓   |
| JPG     | ✓   |      |     |     |     | ✓   | -   |

## API Endpoints

- `GET /api/v1/formats` - Get supported formats
- `POST /api/v1/convert` - Upload and convert file
- `GET /api/v1/conversions` - List all conversions
- `GET /api/v1/conversions/:id` - Get conversion status
- `GET /api/v1/download/:id` - Download converted file
- `DELETE /api/v1/conversions/:id` - Delete conversion

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   React + Vite  │────▶│   FastAPI       │────▶│   PostgreSQL    │
│   Frontend      │     │   Backend       │     │   Database      │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                        ┌────────▼────────┐
                        │   File Storage  │
                        │   (./uploads)   │
                        └─────────────────┘
```

## Scalability

The application is designed to handle 1000+ concurrent users through:

1. **Async Processing**: FastAPI with async/await for non-blocking I/O
2. **Connection Pooling**: PostgreSQL connection pool (20 connections, 10 overflow)
3. **Background Tasks**: FastAPI BackgroundTasks for conversion processing
4. **Stateless Design**: Easy horizontal scaling with load balancer
5. **File Organization**: Organized directory structure by date

## License

MIT
