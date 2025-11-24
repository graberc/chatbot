from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class PDFDocument(Base):
    __tablename__ = "pdf_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False, index=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    num_pages = Column(Integer, nullable=False)
    
    # Relationship to pages
    pages = relationship("PDFPage", back_populates="document", cascade="all, delete-orphan")

class PDFPage(Base):
    __tablename__ = "pdf_pages"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("pdf_documents.id"), nullable=False)
    page_number = Column(Integer, nullable=False)
    image_path = Column(String, nullable=False)
    text = Column(Text, nullable=True)
    
    # Relationship to document
    document = relationship("PDFDocument", back_populates="pages")




