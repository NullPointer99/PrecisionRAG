import fitz  # PyMuPDF
from typing import List, Dict, Any
import io

class DocumentParser:
    def __init__(self):
        pass

    def parse_pdf(self, file_bytes: bytes) -> List[Dict[str, Any]]:
        """
        Parses a PDF file and extracts text page by page.
        """
        pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
        pages_content = []
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)
            
            # Extract text preserving basic block flow, helpful for rudimentary tables
            text = page.get_text("text", sort=True)
            
            pages_content.append({
                "page_number": page_num + 1,
                "text": text.strip()
            })
            
        pdf_document.close()
        return pages_content
        
parser = DocumentParser()
