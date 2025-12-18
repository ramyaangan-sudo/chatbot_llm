# config.py - LOCAL MODEL VERSION (No API key needed)
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    # ====================== LLM CONFIGURATION ======================
    # MODE SELECTION: Set to False to use local model (recommended)
    USE_GEMINI = False
    
    # Gemini API (only if USE_GEMINI = True)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = "gemini-1.5-flash"  # Default, will auto-detect if not available
    
    # Local Model Settings (used when USE_GEMINI = False)
    LOCAL_MODEL_NAME = "local-physics-tutor"  # Small, fast, CPU-friendly
    # Alternative local models you can use:
    # - "mistralai/Mistral-7B-Instruct-v0.3"  # Larger but better quality
    # - "microsoft/phi-2"  # Very small but fast
    # - "google/flan-t5-base"  # Good for question answering
    
    # ====================== RAG CONFIGURATION ======================
    # Embedding Model (CPU optimized)
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector Store
    VECTOR_STORE_PATH = "./data/faiss_index"
    
    # PDF Data Path
    PHYSICS_DATA_PATH = "./data/physics_pdfs"
    
    # RAG Configuration for PDFs
    CHUNK_SIZE = 800
    CHUNK_OVERLAP = 150
    SIMILARITY_TOP_K = 4
    
    # ====================== SERVER CONFIGURATION ======================
    HOST = "0.0.0.0"
    PORT = 8000
    
    # ====================== INITIALIZATION ======================
    def __init__(self):
        # Create necessary directories
        Path(self.PHYSICS_DATA_PATH).mkdir(parents=True, exist_ok=True)
        Path("./data").mkdir(parents=True, exist_ok=True)
        
        # Log configuration
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"🔧 Configuration loaded: {'Gemini' if self.USE_GEMINI else 'Local'} mode")
        logger.info(f"📚 Physics PDFs folder: {self.PHYSICS_DATA_PATH}")
        
        if self.USE_GEMINI and not self.GEMINI_API_KEY:
            logger.warning("⚠️ USE_GEMINI is True but GEMINI_API_KEY not found in .env")

config = Config()