from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.schemas import AskRequest, AnswerResponse, UploadResponse, ChunkCitation
from app.services.parser import parser
from app.services.chunker import chunker
from app.services.vector_store import vector_store
from app.services.reranker import reranker
from app.services.llm import llm_service
import uuid
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def process_and_index_document(document_id: str, file_bytes: bytes):
    try:
        pages = parser.parse_pdf(file_bytes)
        chunks = chunker.chunk_document(document_id, pages)
        vector_store.index_chunks(chunks)
        # In a real app we might update a status DB here
        print(f"Successfully processed and indexed document {document_id}")
    except Exception as e:
        print(f"Error processing document {document_id}: {str(e)}")

@router.post("/upload", response_model=UploadResponse)
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    file_bytes = await file.read()
    document_id = str(uuid.uuid4())
    
    # Process asynchronously
    background_tasks.add_task(process_and_index_document, document_id, file_bytes)
    
    return UploadResponse(
        message="Document uploaded and is being indexed in the background.",
        document_id=document_id,
        chunks_processed=0
    )

@router.post("/ask", response_model=AnswerResponse)
def ask_question(request: AskRequest):
    # 1. Semantic Cache Check
    cached = vector_store.check_cache(request.question)
    if cached:
        return AnswerResponse(**cached["response"])
        
    # 2. Initial Retrieval
    initial_k = max(request.top_k * 4, 20)
    retrieved_chunks = vector_store.search(request.question, top_k=initial_k)
    
    if not retrieved_chunks:
        return AnswerResponse(
            question=request.question,
            answer="No relevant documents found to answer your question.",
            citations=[]
        )
        
    # 3. Reranking
    reranked_chunks = reranker.rerank(request.question, retrieved_chunks, top_k=request.top_k)
    
    # 4. LLM Synthesis
    answer = llm_service.generate_answer(request.question, reranked_chunks)
    
    # 5. Format Reponse
    citations = [
        ChunkCitation(
            id=c["id"],
            text=c["text"],
            page_number=c["page_number"],
            score=c["score"]
        ) for c in reranked_chunks
    ]
    
    response_data = {
        "question": request.question,
        "answer": answer,
        "citations": [c.model_dump() for c in citations]
    }
    
    # 6. Cache the response
    vector_store.cache_response(request.question, response_data)
    
    return AnswerResponse(**response_data)
