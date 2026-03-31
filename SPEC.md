# DocuShift - Document Conversion Platform

## 1. Concept & Vision

DocuShift is a sleek, minimal document conversion platform that transforms files between formats with effortless drag-and-drop simplicity. The experience feels premium and sophisticated—like a luxury tool that professionals would pay for, yet it's freely accessible. The entire interface embraces a monochromatic aesthetic with deep black backgrounds and crisp white typography, creating a focused, distraction-free environment where documents take center stage.

## 2. Design Language

### Aesthetic Direction
**Reference**: Apple's Pro app aesthetic meets Vercel's developer-first design philosophy. Dark mode perfection with intentional negative space.

### Color Palette
```
Primary Background:    #000000 (Pure Black)
Secondary Background:  #0a0a0a (Near Black)
Card Background:       #111111 (Elevated Surface)
Border/Divider:        #1a1a1a (Subtle Separation)
Border Hover:          #333333 (Interactive State)

Primary Text:          #ffffff (Pure White - Main Font)
Secondary Text:        rgba(255, 255, 255, 0.7) (Low Opacity - 70%)
Tertiary Text:         rgba(255, 255, 255, 0.4) (Very Low Opacity - 40%)
Disabled Text:         rgba(255, 255, 255, 0.25) (Disabled State)

Accent Primary:        #ffffff (White - CTAs)
Accent Hover:          #e0e0e0 (Slightly Dimmed White)
Success:               #22c55e (Green for success states)
Error:                 #ef4444 (Red for errors)
Progress:              #ffffff (White progress indicators)
```

### Typography
```
Primary Font: "Inter", system-ui, -apple-system, sans-serif
Monospace:    "JetBrains Mono", "Fira Code", monospace

Headings:
  - H1: 48px, 700 weight, -0.02em tracking
  - H2: 32px, 600 weight, -0.01em tracking
  - H3: 24px, 600 weight

Body:
  - Large: 18px, 400 weight, 1.6 line-height
  - Base: 16px, 400 weight, 1.5 line-height
  - Small: 14px, 400 weight

Labels:
  - Caption: 12px, 500 weight, 0.05em tracking, uppercase
```

### Spatial System
```
Base unit: 4px
Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64, 96px
Border radius: 8px (small), 12px (medium), 16px (large), 24px (xl)
Max content width: 1200px
Card padding: 32px
```

### Motion Philosophy
```
Transitions: 200ms ease-out (micro), 400ms ease-out (page)
Hover states: 150ms ease
Upload animations: Spring physics, 500ms duration
Progress indicators: Smooth 60fps continuous animation
Staggered reveals: 50ms delay between items
```

### Visual Assets
- Icons: Lucide React (consistent 1.5px stroke weight)
- Upload zone: Dashed border with subtle pulse animation
- File previews: Generic document icons with format-specific colors
- Background: Subtle radial gradient from #0a0a0a center to #000000 edges

## 3. Layout & Structure

### Page Architecture

**Header (Fixed, 72px height)**
- Logo left: "DocuShift" in Inter 600 weight
- Navigation right: minimal, single "Dashboard" link
- Subtle bottom border: #1a1a1a

**Hero Section (Landing/Home)**
- Large headline with animation on load
- Upload zone as the primary CTA (centered, prominent)
- Supported formats displayed as subtle pills below

**Upload Zone (Central Focus)**
- 400px × 300px drop zone
- Dashed border (#333333) with hover state
- Animated icon (document with arrow)
- "Drop files here or click to browse" text
- File type indicator showing selected format

**Conversion Dashboard**
- Recent conversions list with status indicators
- File cards showing: name, size, format, status, timestamp
- Download button for completed conversions
- Delete option for cleanup

**Footer (Minimal)**
- Copyright text in tertiary text color
- "Built for speed" tagline

### Responsive Strategy
```
Desktop (>1024px): Full layout, 3-column format grid
Tablet (768-1024px): 2-column format grid
Mobile (<768px): Single column, stacked layout, smaller drop zone
```

## 4. Features & Interactions

### Core Features

**1. File Upload**
- Drag and drop with visual feedback (border color change, scale up 1.02x)
- Click to open file browser
- Multi-file support (up to 5 files simultaneously)
- File validation: type, size (max 50MB per file)
- Immediate metadata extraction and display

**2. Format Selection**
- Source format: Auto-detected from file extension
- Target format: Dropdown with valid conversions only
- Visual format cards showing supported types:
  - PDF (from: doc, docx, txt, rtf, odt, images)
  - DOCX (from: pdf, txt, rtf, odt)
  - TXT (from: pdf, doc, docx, rtf, odt)
  - PNG/JPG (from: pdf, doc, docx)
  - And more...

**3. Conversion Processing**
- Real-time progress indicator (percentage + visual bar)
- Status states: Queued → Processing → Completed → Error
- Estimated time remaining
- Cancel option for long conversions

**4. Download & Export**
- Single click download for completed files
- "Download All" for batch conversions
- Auto-cleanup of files after 24 hours (with notice)

**5. Conversion History**
- Persistent history per session (stored in DB)
- File name, original format, target format, status, timestamp
- Re-download capability
- Clear history option

### Interaction Details

**Upload Zone Hover:**
```
Border: #333333 → #555555
Background: transparent → rgba(255,255,255,0.02)
Icon: subtle scale(1.05)
Text: opacity 0.7 → 1
```

**File Card Hover:**
```
Background: #111111 → #1a1a1a
Transform: translateY(-2px)
Shadow: 0 8px 32px rgba(0,0,0,0.4)
```

**Button States:**
```
Default: bg #ffffff, text #000000
Hover: bg #e0e0e0
Active: bg #cccccc, scale(0.98)
Disabled: bg #333333, text #666666
Loading: spinner animation, disabled interaction
```

**Error States:**
```
Input error: Red border (#ef4444), error message below
API error: Toast notification, top-right, auto-dismiss 5s
Conversion error: File card with error icon, retry option
```

**Empty States:**
```
No files uploaded: "Drop your first document to get started"
No history: "Your conversion history will appear here"
No conversions found: "No files match your search"
```

## 5. Component Inventory

### UploadZone
- States: default, hover, drag-over, uploading, error
- Shows: dashed border container, upload icon, instruction text, supported formats
- Drag-over: solid border, background tint, icon animation

### FileCard
- States: uploading, processing, completed, error
- Shows: file icon, filename (truncated), size, format badges, action buttons
- Completed: green checkmark, download button
- Error: red X, error message, retry button

### FormatSelector
- Dropdown with searchable format list
- Format badges with icons
- Disabled formats grayed out with tooltip explaining why

### ProgressBar
- Thin horizontal bar (4px height)
- White fill on black background
- Percentage label optional
- Animated shimmer effect during processing

### Toast Notifications
- Position: top-right, 24px margin
- Types: success (green accent), error (red accent), info (white accent)
- Auto-dismiss with progress indicator
- Stack up to 3 notifications

### Navigation
- Simple header with logo and single nav item
- Active state: white text
- Hover: opacity change

### Modal
- Centered overlay with backdrop blur
- Card container with close button
- Used for: file details, settings, confirmations

## 6. Technical Approach

### Architecture Overview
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

### Frontend Stack
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: CSS Modules + CSS Variables (no Tailwind)
- **State Management**: React Query for server state, Zustand for UI state
- **HTTP Client**: Axios
- **Icons**: Lucide React

### Backend Stack
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0 with async support
- **Migrations**: Alembic
- **File Processing**: 
  - python-docx for DOCX
  - PyPDF2/pdfplumber for PDF
  - python-pptx for PPTX
  - Pillow for images
- **Task Queue**: FastAPI BackgroundTasks (can scale to Redis+RQ later)
- **Validation**: Pydantic v2

### API Design

**Endpoints:**
```
POST   /api/v1/convert          - Upload and start conversion
GET    /api/v1/conversions     - List all conversions
GET    /api/v1/conversions/:id - Get conversion status
GET    /api/v1/download/:id    - Download converted file
DELETE /api/v1/conversions/:id - Cancel/delete conversion
GET    /api/v1/formats         - Get supported formats
GET    /api/v1/health          - Health check
```

**Request/Response Shapes:**

```typescript
// POST /api/v1/convert
Request: multipart/form-data
{
  "file": File,
  "target_format": "pdf" | "docx" | "txt" | ...
}

Response: 201
{
  "id": "uuid",
  "filename": "document.docx",
  "original_format": "docx",
  "target_format": "pdf",
  "status": "queued",
  "created_at": "ISO timestamp"
}

// GET /api/v1/conversions/:id
Response: 200
{
  "id": "uuid",
  "filename": "document.docx",
  "original_format": "docx",
  "target_format": "pdf",
  "status": "processing" | "completed" | "error",
  "progress": 45,
  "download_url": "/api/v1/download/uuid",
  "error_message": null,
  "created_at": "ISO timestamp",
  "completed_at": "ISO timestamp"
}
```

### Data Model

**Conversion Table:**
```sql
CREATE TABLE conversions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  filename VARCHAR(255) NOT NULL,
  original_format VARCHAR(10) NOT NULL,
  target_format VARCHAR(10) NOT NULL,
  file_path VARCHAR(500),
  converted_path VARCHAR(500),
  file_size BIGINT,
  status VARCHAR(20) DEFAULT 'pending',
  progress INTEGER DEFAULT 0,
  error_message TEXT,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP
);

CREATE INDEX idx_conversions_status ON conversions(status);
CREATE INDEX idx_conversions_created ON conversions(created_at DESC);
```

### Scalability Considerations (1000+ users)
1. **Async Processing**: FastAPI BackgroundTasks for non-blocking conversions
2. **Database**: Connection pooling with asyncpg
3. **File Storage**: Organized directory structure (/uploads/YYYY/MM/DD/)
4. **API Rate Limiting**: 100 requests/minute per user
5. **CORS Configuration**: Proper origin whitelisting
6. **Stateless Design**: Easy horizontal scaling with load balancer
7. **File Cleanup**: Automatic cleanup of files older than 24 hours

### Supported Conversions
```
PDF  ← DOCX, DOC, TXT, RTF, ODT, PNG, JPG, PPTX
DOCX ← PDF, TXT, RTF, ODT
TXT  ← PDF, DOCX, DOC, RTF, ODT
RTF  ← PDF, DOCX, DOC, TXT, ODT
ODT  ← PDF, DOCX, DOC, TXT, RTF
PNG  ← PDF, DOCX, JPG
JPG  ← PDF, DOCX, PNG
PPTX ← PDF (slides as images)
```

## 7. Security Considerations
- File type validation by magic bytes, not just extension
- Max file size: 50MB
- File name sanitization
- No directory traversal in file paths
- CORS restricted to frontend origin
- Input validation with Pydantic
