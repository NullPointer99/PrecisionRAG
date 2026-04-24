from app.core.config import settings
from typing import List, Dict, Any
import google.generativeai as genai

class LLMService:
    def __init__(self):
        self.use_mock = settings.GEMINI_API_KEY is None or settings.GEMINI_API_KEY == ""
        if not self.use_mock:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generate_answer(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        context_str = "\n\n".join(
            [f"--- Chunk {i+1} (Page {c['page_number']}) ---\n{c['text']}" for i, c in enumerate(context_chunks)]
        )
        
        prompt = f"""You are a helpful and intelligent assistant. 
Please answer the user's question based strictly on the provided context below.
If the context does not contain the answer, say "I cannot find the answer in the provided documents."
Cite the chunks using their page numbers when you provide information.

Context:
{context_str}

Question: {query}
Answer:"""

        if self.use_mock:
            return f"""**[MOCK MODE ACTIVE]** 
To enable the Gemini LLM, set GEMINI_API_KEY in your .env file or environment variables. 
Based on retrieved context, here is a synthesized answer overview:

{chr(10).join([f'- Page {c["page_number"]}: {c["text"][:120]}...' for c in context_chunks])}"""
            
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error communicating with Gemini API: {str(e)}"

llm_service = LLMService()
