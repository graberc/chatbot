from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
from typing import List

from database import SessionLocal, engine, init_db
from models import PDFDocument, PDFPage, Base
from pdf_processor import process_pdf

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PDF Processing API",
    description="API for converting PDFs to images and extracting text",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/")
async def root():
    return {"message": "PDF Processing API", "version": "1.0.0"}

@app.post("/upload-pdf/")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file and process it:
    - Convert each page to an image
    - Extract text from each page
    - Store everything in the database
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    db: Session = SessionLocal()
    try:
        # Save uploaded file temporarily
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process the PDF
        result = process_pdf(temp_path, file.filename, db)
        
        # Clean up temporary file
        os.remove(temp_path)
        
        return JSONResponse(content=result)
    
    except Exception as e:
        # Clean up temporary file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    
    finally:
        db.close()

@app.get("/documents/")
async def get_documents():
    """Get list of all processed documents"""
    db: Session = SessionLocal()
    try:
        documents = db.query(PDFDocument).all()
        return {
            "documents": [
                {
                    "id": doc.id,
                    "filename": doc.filename,
                    "upload_date": doc.upload_date.isoformat(),
                    "num_pages": doc.num_pages
                }
                for doc in documents
            ]
        }
    finally:
        db.close()

@app.get("/documents/{document_id}")
async def get_document(document_id: int):
    """Get details of a specific document including pages"""
    db: Session = SessionLocal()
    try:
        document = db.query(PDFDocument).filter(PDFDocument.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        pages = db.query(PDFPage).filter(PDFPage.document_id == document_id).all()
        
        return {
            "id": document.id,
            "filename": document.filename,
            "upload_date": document.upload_date.isoformat(),
            "num_pages": document.num_pages,
            "pages": [
                {
                    "page_number": page.page_number,
                    "image_path": page.image_path,
                    "text": page.text,
                    "text_length": len(page.text) if page.text else 0
                }
                for page in pages
            ]
        }
    finally:
        db.close()

@app.get("/documents/{document_id}/pages/{page_number}/image")
async def get_page_image(document_id: int, page_number: int):
    """Get the image file for a specific page"""
    from fastapi.responses import FileResponse
    
    db: Session = SessionLocal()
    try:
        page = db.query(PDFPage).filter(
            PDFPage.document_id == document_id,
            PDFPage.page_number == page_number
        ).first()
        
        if not page or not os.path.exists(page.image_path):
            raise HTTPException(status_code=404, detail="Page image not found")
        
        return FileResponse(page.image_path, media_type="image/png")
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)




