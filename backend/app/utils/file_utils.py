"""File utilities for extracting text from various document formats."""
import PyPDF2
from docx import Document
from io import BytesIO
import logging

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file.
    
    Args:
        file_content: PDF file content as bytes
        
    Returns:
        str: Extracted text
        
    Raises:
        ValueError: If PDF processing fails
    """
    try:
        pdf_file = BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        if len(pdf_reader.pages) == 0:
            raise ValueError("PDF file is empty")
        
        text_parts = []
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        extracted_text = "\n".join(text_parts).strip()
        
        if not extracted_text:
            raise ValueError("No text could be extracted from PDF")
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters from PDF")
        return extracted_text
        
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {str(e)}")
        raise ValueError(f"Failed to process PDF file: {str(e)}")


def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file.
    
    Args:
        file_content: DOCX file content as bytes
        
    Returns:
        str: Extracted text
        
    Raises:
        ValueError: If DOCX processing fails
    """
    try:
        docx_file = BytesIO(file_content)
        doc = Document(docx_file)
        
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)
        
        extracted_text = "\n".join(text_parts).strip()
        
        if not extracted_text:
            raise ValueError("No text could be extracted from DOCX")
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters from DOCX")
        return extracted_text
        
    except Exception as e:
        logger.error(f"Error extracting text from DOCX: {str(e)}")
        raise ValueError(f"Failed to process DOCX file: {str(e)}")


def extract_text_from_txt(file_content: bytes) -> str:
    """Extract text from TXT file.
    
    Args:
        file_content: TXT file content as bytes
        
    Returns:
        str: Extracted text
        
    Raises:
        ValueError: If TXT processing fails
    """
    try:
        # Try UTF-8 first, fall back to latin-1
        try:
            extracted_text = file_content.decode('utf-8').strip()
        except UnicodeDecodeError:
            extracted_text = file_content.decode('latin-1').strip()
        
        if not extracted_text:
            raise ValueError("Text file is empty")
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters from TXT")
        return extracted_text
        
    except Exception as e:
        logger.error(f"Error extracting text from TXT: {str(e)}")
        raise ValueError(f"Failed to process text file: {str(e)}")


def extract_text_from_file(file_content: bytes, filename: str) -> str:
    """Extract text from various file formats based on extension.
    
    Args:
        file_content: File content as bytes
        filename: Original filename with extension
        
    Returns:
        str: Extracted text
        
    Raises:
        ValueError: If file format is not supported or extraction fails
    """
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_text_from_pdf(file_content)
    elif filename_lower.endswith('.docx'):
        return extract_text_from_docx(file_content)
    elif filename_lower.endswith('.txt'):
        return extract_text_from_txt(file_content)
    else:
        raise ValueError(f"Unsupported file format. Please upload PDF, DOCX, or TXT files. Got: {filename}")
