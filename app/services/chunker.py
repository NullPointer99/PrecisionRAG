from typing import List, Dict, Any

class TextChunker:
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(self, document_id: str, pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Chunks the text of pages into smaller segments with overlap.
        """
        chunks = []
        chunk_id_counter = 0
        
        for page in pages:
            text = page["text"]
            page_num = page["page_number"]
            
            if not text:
                continue
                
            start = 0
            while start < len(text):
                end = min(start + self.chunk_size, len(text))
                # Optional: find nearest space to avoid breaking words
                if end < len(text):
                    last_space = max(text.rfind(' ', start, end), text.rfind('\n', start, end))
                    if last_space != -1 and last_space > start + self.overlap:
                        end = last_space
                
                chunk_text = text[start:end].strip()
                if len(chunk_text) > 50:
                    chunks.append({
                        "id": f"{document_id}_p{page_num}_c{chunk_id_counter}",
                        "document_id": document_id,
                        "text": chunk_text,
                        "page_number": page_num
                    })
                    chunk_id_counter += 1
                
                start = end - self.overlap
                
        return chunks

chunker = TextChunker()
