# Document QA Retrieval Pipeline

An end-to-end, high-performance RAG (Retrieval-Augmented Generation) backend built with Python, FastAPI, and Qdrant. This project demonstrates advanced semantic search concepts, including PDF parsing, chunking geometry, dense vector retrieval, cross-encoder reranking, and semantic caching—all designed to operate locally **free of cost**, with zero external database dependencies.

## Features

- **Blazing Fast API**: Built on top of FastAPI for asynchronous workflow handling.
- **On-Device Embeddings**: Uses `FastEmbed` for generating high-quality dense vector embeddings on CPU locally without using paid APIs.
- **Serverless Vector Storage**: Uses `qdrant-client` in local-disk mode. The dynamic vectors are saved to `./qdrant_data` without requiring a bulky Docker container.
- **Cross-Encoder Reranking**: Re-scores initial broad retrieval using `SentenceTransformers` (`ms-marco-MiniLM-L-6-v2`) to massively boost the precision and relevance of context chunks.
- **Semantic Caching**: Implements an innovative caching layer returning instantaneous identical answers if a subsequent question's intent matches a previous query (>95% cosine similarity).
- **Graceful Fallbacks**: Generates context-grounded LLM answers using the Google Gemini free API, falling back to a structured mock output if no key is provided.

## Architecture

1. **Ingestion (`POST /upload`)**:
   - `PyMuPDF` extracts text and structures (like tables).
   - Text is chunked with sliding window algorithms protecting contextual boundaries.
   - Text chunks are passed to `FastEmbed` to generate embeddings and upserted into the local Qdrant Vector Store.

2. **Querying (`POST /ask`)**:
   - Semantic Cache intercepts the query if it was asked before.
   - Initial high-recall search fetches the top 20 candidate chunks.
   - The Cross-Encoder reranker evaluates each chunk against the query, establishing a strict high-precision top 5.
   - The LLM synthesizes an intelligent answer and provides precise `page_number` and `score` citations.

## Getting Started

### Prerequisites

- Python 3.9+ 
- (Optional) `GEMINI_API_KEY` to enable the generative answers.

### Installation

1. Clone this repository.
2. Create a virtual environment and install the dependencies:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On standard unix:
   # source venv/bin/activate  
   pip install -r requirements.txt
   ```
3. Set your environment variables via an `.env` file in the root directory:
   ```env
   # Optional: Leave blank to use MOCK mode
   GEMINI_API_KEY="your_free_gemini_key_here"
   ```

### Running the Server

Start the application using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available at [http://localhost:8000](http://localhost:8000). You can visit the interactive Swagger UI at [http://localhost:8000/docs](http://localhost:8000/docs) to test the endpoints!

## Real-World Challenges Addresssed

- **Retrieval Speed vs. Answer Relevance**: By implementing an initial lightweight dense search followed by a heavier Cross-Encoder reranker, the pipeline mathematically aligns retrieval volume while distilling maximum accuracy.
- **Cold Start AI Queries**: Caching past answers in Qdrant ensures highly requested knowledge is retrieved instantaneously, reducing LLM calls by leveraging Vector DB queries instead.

---
*Built as a scalable backend architecture project showcasing modern Artificial Intelligence engineering strategies.*
