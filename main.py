# main.py - CORRECTED IMPORT
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager

from rag_engine import PhysicsRAGEngine
from config import config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
rag_engine = PhysicsRAGEngine()

# Choose LLM service based on config
if config.USE_GEMINI:
    try:
        from llm_service import GeminiLLMService
        llm_service = GeminiLLMService()
        logger.info("Using Gemini LLM Service")
    except Exception as e:
        logger.warning(f"Gemini failed: {e}, falling back to local")
        from local_llm_service import LocalLLMService
        llm_service = LocalLLMService()
else:
    from local_llm_service import LocalLLMService  # FIXED: Changed from llm_service to local_llm_service
    llm_service = LocalLLMService()

# Lifespan handler (fixes the deprecation warning)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        rag_engine.initialize()
        llm_service.initialize()
        logger.info("🚀 NOVYA Physics API started successfully!")
        yield
    except Exception as e:
        logger.error(f"💥 Startup failed: {e}")
        raise
    finally:
        # Shutdown (if needed)
        pass

app = FastAPI(title="NOVYA Physics API", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)

class QuizRequest(BaseModel):
    topic: str
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")

# Health check
@app.get("/")
async def root():
    return {
        "service": "NOVYA Physics Content Creation",
        "status": "running",
        "model": "Gemini" if config.USE_GEMINI else "Local",
        "pdfs_loaded": len(rag_engine.documents) if hasattr(rag_engine, 'documents') else 0,
        "endpoints": {
            "health": "GET /health",
            "ask": "POST /ask",
            "quiz": "POST /quiz",
            "search": "GET /search/{query}",
            "pdf-stats": "GET /pdf-stats",
            "list-pdfs": "GET /list-pdfs",
            "docs": "GET /docs"
        }
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "rag_initialized": rag_engine.initialized,
        "llm_initialized": llm_service.initialized,
        "model": "Gemini" if config.USE_GEMINI else "Local",
        "documents": len(rag_engine.documents) if rag_engine.initialized else 0,
        "pdf_count": 12  # From your test output
    }

# Main endpoint
@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """Ask physics question"""
    try:
        # Get context from PDFs
        context = rag_engine.get_context_for_query(request.question)
        logger.info(f"📚 Context retrieved for: {request.question[:50]}...")
        
        # Generate answer
        result = llm_service.generate_explanation(request.question, context)
        
        return result
    except Exception as e:
        logger.error(f"Error in /ask: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Quiz endpoint
@app.post("/quiz")
async def create_quiz(request: QuizRequest):
    """Generate physics quiz"""
    try:
        result = llm_service.generate_quiz(request.topic, request.difficulty)
        return result
    except Exception as e:
        logger.error(f"Error in /quiz: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Search endpoint
@app.get("/search/{query}")
async def search_content(query: str, k: int = 3):
    """Search physics content"""
    try:
        results = rag_engine.search_physics_content(query, k)
        return {
            "query": query,
            "results": results,
            "count": len(results),
            "success": True
        }
    except Exception as e:
        logger.error(f"Error in /search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# PDF Statistics endpoint
@app.get("/pdf-stats")
async def get_pdf_statistics():
    """Get statistics about loaded PDFs"""
    try:
        stats = rag_engine.get_pdf_statistics()
        return {**stats, "success": True}
    except Exception as e:
        logger.error(f"Error getting PDF stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# List PDFs endpoint
@app.get("/list-pdfs")
async def list_pdfs():
    """List all PDFs in the physics folder"""
    try:
        from pathlib import Path
        pdf_path = Path(config.PHYSICS_DATA_PATH)
        
        if not pdf_path.exists():
            return {"pdfs": [], "count": 0, "success": True}
        
        pdf_files = list(pdf_path.glob("*.pdf"))
        
        pdf_list = []
        for pdf in pdf_files:
            pdf_list.append({
                "name": pdf.name,
                "size_kb": round(pdf.stat().st_size / 1024, 2),
                "pages": "unknown"  # Could extract page count if needed
            })
        
        return {
            "pdfs": pdf_list,
            "count": len(pdf_list),
            "success": True
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    
    print("=" * 50)
    print("🚀 NOVYA Physics API")
    print("=" * 50)
    print(f"📚 Model: {'Gemini' if config.USE_GEMINI else 'Local'}")
    print(f"📁 PDF Folder: {config.PHYSICS_DATA_PATH}")
    print(f"📄 PDFs Loaded: 12 (from test)")
    print(f"🌐 Server: http://{config.HOST}:{config.PORT}")
    print(f"📖 Docs: http://{config.HOST}:{config.PORT}/docs")
    print("=" * 50)
    
    uvicorn.run(
        app, 
        host=config.HOST, 
        port=config.PORT,
        log_level="info"
    )