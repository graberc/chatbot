import os
from pdf2image import convert_from_path
import pdfplumber
from sqlalchemy.orm import Session
from models import PDFDocument, PDFPage
from datetime import datetime

# Create directory for storing images if it doesn't exist
IMAGES_DIR = "pdf_images"
os.makedirs(IMAGES_DIR, exist_ok=True)

def process_pdf(pdf_path: str, filename: str, db: Session) -> dict:
    """
    Process a PDF file:
    1. Convert each page to an image
    2. Extract text from each page
    3. Store in database
    
    Returns a dictionary with processing results
    """
    try:
        # Convert PDF pages to images
        images = convert_from_path(pdf_path, dpi=200)
        num_pages = len(images)
        
        # Create document record
        document = PDFDocument(
            filename=filename,
            upload_date=datetime.utcnow(),
            num_pages=num_pages
        )
        db.add(document)
        db.flush()  # Get the document ID
        
        # Extract text using pdfplumber
        extracted_texts = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                extracted_texts.append(text)
        
        # Save images and create page records
        pages_data = []
        for i, (image, text) in enumerate(zip(images, extracted_texts), start=1):
            # Save image
            image_filename = f"doc_{document.id}_page_{i}.png"
            image_path = os.path.join(IMAGES_DIR, image_filename)
            image.save(image_path, "PNG")
            
            # Create page record
            page_record = PDFPage(
                document_id=document.id,
                page_number=i,
                image_path=image_path,
                text=text
            )
            db.add(page_record)
            
            pages_data.append({
                "page_number": i,
                "image_path": image_path,
                "text_length": len(text)
            })
        
        # Commit all changes
        db.commit()
        
        return {
            "success": True,
            "document_id": document.id,
            "filename": filename,
            "num_pages": num_pages,
            "pages": pages_data,
            "message": f"Successfully processed {num_pages} pages"
        }
    
    except Exception as e:
        db.rollback()
        raise Exception(f"Error processing PDF: {str(e)}")




