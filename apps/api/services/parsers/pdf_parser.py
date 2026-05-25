import logging
import pymupdf
from typing import Optional
import pytesseract
import os

# Windows Tesseract path configuration
if os.name == 'nt':
    pytesseract.pytesseract.tesseract_cmd = (
        r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    )

logger = logging.getLogger(__name__)

def extract_text(pdf_bytes: bytes) -> tuple[str, bool]:
    """
    Extract text from PDF bytes.
    Returns: (extracted_text, ocr_was_used)
    
    Strategy:
    1. First try PyMuPDF direct text extraction
    2. If text is too short (< 100 chars), PDF is likely scanned
    3. Fall back to OCR using pytesseract
    """
    
    # Step 1: Try direct text extraction
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        
        # If enough text extracted, return directly
        if len(text.strip()) >= 100:
            logger.info(f"Direct extraction: {len(text)} chars")
            return text.strip(), False
            
        logger.info("Text too short, trying OCR...")
        
    except Exception as e:
        logger.warning(f"PyMuPDF failed: {e}, trying OCR...")
    
    # Step 2: Fall back to OCR
    return _extract_with_ocr(pdf_bytes)


def _extract_with_ocr(pdf_bytes: bytes) -> tuple[str, bool]:
    """Convert PDF pages to images and run OCR"""
    try:
        import pytesseract
        from pdf2image import convert_from_bytes
        from PIL import Image
        
        logger.info("Running OCR on scanned PDF...")
        
        # Convert PDF to images (300 DPI for good OCR accuracy)
        images = convert_from_bytes(
            pdf_bytes,
            dpi=300,
            fmt="jpeg"
        )
        
        ocr_text = ""
        for i, image in enumerate(images):
            # Run OCR with English + Hindi support
            page_text = pytesseract.image_to_string(
                image,
                lang="eng",  # Use "eng+hin" if Hindi OCR needed
                config="--psm 6"  # Assume uniform block of text
            )
            ocr_text += f"\n--- Page {i+1} ---\n{page_text}"
            logger.info(f"OCR page {i+1}: {len(page_text)} chars")
        
        if len(ocr_text.strip()) < 50:
            logger.warning("OCR produced very little text")
            return "Could not extract text from this PDF. Please ensure the PDF is readable.", True
            
        logger.info(f"OCR complete: {len(ocr_text)} chars total")
        return ocr_text.strip(), True
        
    except ImportError as e:
        logger.error(f"OCR dependencies missing: {e}")
        return "OCR not available. Please install pytesseract and pdf2image.", True
    except Exception as e:
        logger.error(f"OCR failed: {e}")
        return f"Could not process this PDF. Error: {str(e)}", True


def get_pdf_info(pdf_bytes: bytes) -> dict:
    """Get basic PDF metadata"""
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        info = {
            "page_count": len(doc),
            "file_size_kb": round(len(pdf_bytes) / 1024, 1)
        }
        doc.close()
        return info
    except:
        return {"page_count": 0, "file_size_kb": 0}
