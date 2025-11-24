# PDF Processing API

A Python API built with FastAPI that processes PDF files by converting them to images and extracting text, then storing the results in a database.

## Features

- Upload PDF files via REST API
- Convert each PDF page to a PNG image
- Extract text from each page
- Store documents, pages, images, and text in a SQLite database
- Retrieve documents and pages via API endpoints
- View page images directly through the API

## Requirements

- Python 3.8+
- poppler (required for pdf2image)
  - Windows: Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases/) and add to PATH
  - macOS: `brew install poppler`
  - Linux: `sudo apt-get install poppler-utils`

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure poppler is installed and accessible in your PATH (for pdf2image)

## Usage

1. Start the API server:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload
```

2. The API will be available at `http://localhost:8000`

3. Access the interactive API documentation at:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Upload PDF
```
POST /upload-pdf/
```
Upload a PDF file for processing. Returns document ID and processing results.

Example using curl:
```bash
curl -X POST "http://localhost:8000/upload-pdf/" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_document.pdf"
```

### Get All Documents
```
GET /documents/
```
Returns a list of all processed documents.

### Get Document Details
```
GET /documents/{document_id}
```
Returns detailed information about a specific document, including all pages.

### Get Page Image
```
GET /documents/{document_id}/pages/{page_number}/image
```
Returns the PNG image for a specific page.

## Database

The application uses SQLite by default (database file: `pdf_processing.db`). The database contains two tables:

- `pdf_documents`: Stores document metadata
- `pdf_pages`: Stores page information, image paths, and extracted text

To use a different database (e.g., PostgreSQL), modify the `SQLALCHEMY_DATABASE_URL` in `database.py`.

## Project Structure

```
.
├── main.py              # FastAPI application and endpoints
├── models.py            # SQLAlchemy database models
├── database.py          # Database configuration and session management
├── pdf_processor.py     # PDF processing logic
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── pdf_images/         # Directory where page images are stored (created automatically)
└── pdf_processing.db   # SQLite database (created automatically)
```

## Libraries Used

- **FastAPI**: Modern, fast web framework for building APIs
- **pdf2image**: Converts PDF pages to images
- **pdfplumber**: Extracts text from PDFs
- **PyPDF2**: Additional PDF processing capabilities
- **SQLAlchemy**: Database ORM
- **Pillow**: Image processing
- **Uvicorn**: ASGI server

## Notes

- Images are stored in the `pdf_images/` directory
- The database is automatically created on first run
- Temporary PDF files are cleaned up after processing
- Default image DPI is 200 (can be adjusted in `pdf_processor.py`)




