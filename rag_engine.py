# rag_engine.py
import os
import json
import logging
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path

from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PhysicsRAGEngine:
    """RAG engine for multiple physics PDFs"""
    
    def __init__(self):
        self.embedding_model = None
        self.vector_index = None
        self.documents = []
        self.doc_metadata = []
        self.initialized = False
        
    def initialize(self):
        """Initialize the RAG engine"""
        logger.info("🚀 Initializing Physics RAG Engine for PDFs...")
        
        try:
            # Load embedding model
            self._load_embedding_model()
            
            # Load or create vector index
            if self._index_exists():
                self._load_existing_index()
            else:
                self._create_new_index_from_pdfs()
                
            self.initialized = True
            logger.info(f"✅ RAG Engine ready with {len(self.documents)} document chunks")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG engine: {e}")
            raise
    
    def _load_embedding_model(self):
        """Load CPU-optimized embedding model"""
        logger.info(f"📥 Loading embedding model: {config.EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(config.EMBEDDING_MODEL, device='cpu')
        logger.info("✅ Embedding model loaded")
    
    def _index_exists(self) -> bool:
        """Check if FAISS index exists"""
        index_path = Path(f"{config.VECTOR_STORE_PATH}.index")
        return index_path.exists()
    
    def _load_existing_index(self):
        """Load existing FAISS index"""
        logger.info("📂 Loading existing FAISS index...")
        
        try:
            self.vector_index = faiss.read_index(f"{config.VECTOR_STORE_PATH}.index")
            
            # Load document metadata
            meta_path = Path(f"{config.VECTOR_STORE_PATH}_meta.json")
            if meta_path.exists():
                with open(meta_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.documents = data['documents']
                    self.doc_metadata = data['metadata']
                    logger.info(f"✅ Loaded {len(self.documents)} document chunks")
            else:
                logger.warning("⚠️ No metadata found")
                
        except Exception as e:
            logger.error(f"❌ Error loading index: {e}")
            self._create_new_index_from_pdfs()
    
    def _create_new_index_from_pdfs(self):
        """Create index from multiple physics PDFs"""
        logger.info("🆕 Creating new index from physics PDFs...")
        
        # Extract text from all PDFs
        pdf_texts, pdf_metadata = self._extract_text_from_pdfs()
        
        if not pdf_texts:
            logger.warning("⚠️ No PDFs found, creating sample content")
            pdf_texts = [self._get_sample_physics_content()]
            pdf_metadata = [{"source": "sample.pdf", "type": "sample"}]
        
        # Chunk the PDF texts
        logger.info(f"✂️ Chunking {len(pdf_texts)} PDF texts...")
        self.documents, self.doc_metadata = self._chunk_pdf_texts(pdf_texts, pdf_metadata)
        
        # Create embeddings
        logger.info(f"🔢 Creating embeddings for {len(self.documents)} chunks...")
        embeddings = self.embedding_model.encode(
            self.documents,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.vector_index = faiss.IndexFlatIP(dimension)
        self.vector_index.add(embeddings.astype('float32'))
        
        # Save index
        faiss.write_index(self.vector_index, f"{config.VECTOR_STORE_PATH}.index")
        
        # Save metadata
        meta_data = {
            'documents': self.documents,
            'metadata': self.doc_metadata,
            'dimension': dimension,
            'count': len(self.documents),
            'pdf_count': len(pdf_texts)
        }
        
        with open(f"{config.VECTOR_STORE_PATH}_meta.json", 'w', encoding='utf-8') as f:
            json.dump(meta_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Created index with {len(self.documents)} chunks from {len(pdf_texts)} PDFs")
    
    def _extract_text_from_pdfs(self) -> Tuple[List[str], List[Dict]]:
        """Extract text from all PDFs in physics folder"""
        data_path = Path(config.PHYSICS_DATA_PATH)
        pdf_texts = []
        pdf_metadata = []
        
        if not data_path.exists():
            logger.warning(f"📁 Data path not found: {data_path}")
            return pdf_texts, pdf_metadata
        
        # Find all PDF files
        pdf_files = list(data_path.glob("**/*.pdf"))
        logger.info(f"📚 Found {len(pdf_files)} PDF files")
        
        if not pdf_files:
            return pdf_texts, pdf_metadata
        
        for pdf_file in pdf_files:
            try:
                logger.info(f"📄 Processing: {pdf_file.name}")
                text = self._extract_pdf_text(pdf_file)
                
                if text and len(text.strip()) > 100:
                    pdf_texts.append(text)
                    pdf_metadata.append({
                        'source': pdf_file.name,
                        'path': str(pdf_file),
                        'type': 'pdf'
                    })
                    logger.info(f"  ✓ Extracted {len(text):,} characters")
                else:
                    logger.warning(f"  ⚠️ PDF has little/no text: {pdf_file.name}")
                    
            except Exception as e:
                logger.error(f"  ❌ Error processing {pdf_file.name}: {e}")
        
        logger.info(f"✅ Extracted text from {len(pdf_texts)} PDFs")
        return pdf_texts, pdf_metadata
    
    def _extract_pdf_text(self, pdf_path: Path) -> str:
        """Extract text from a single PDF file"""
        try:
            from pypdf import PdfReader
            
            reader = PdfReader(pdf_path)
            text_parts = []
            
            for page_num, page in enumerate(reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        clean_text = self._clean_text(page_text)
                        if clean_text:
                            text_parts.append(clean_text)
                except Exception as e:
                    logger.warning(f"    ⚠️ Error on page {page_num}: {e}")
                    continue
            
            return "\n\n".join(text_parts)
            
        except Exception as e:
            logger.error(f"    ❌ PDF extraction failed: {e}")
            return ""
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove header/footer-like patterns
        text = re.sub(r'\d+\s*/\s*\d+', '', text)
        text = re.sub(r'Page\s*\d+', '', text, flags=re.IGNORECASE)
        # Fix common issues
        text = text.replace('\x00', '')
        text = text.strip()
        return text
    
    def _chunk_pdf_texts(self, pdf_texts: List[str], metadata: List[Dict]) -> Tuple[List[str], List[Dict]]:
        """Intelligently chunk PDF texts"""
        chunks = []
        chunk_metadata = []
        
        for text, meta in zip(pdf_texts, metadata):
            # Split by natural boundaries
            sections = self._split_by_sections(text)
            
            for section_num, section in enumerate(sections, 1):
                # Further split long sections
                section_chunks = self._split_text_by_length(section, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
                
                for chunk_num, chunk in enumerate(section_chunks, 1):
                    if len(chunk.strip()) > 50:
                        chunks.append(chunk)
                        chunk_metadata.append({
                            **meta,
                            'chunk_id': f"{meta['source']}_s{section_num}_c{chunk_num}",
                            'section': section_num,
                            'chunk': chunk_num,
                            'char_count': len(chunk)
                        })
        
        logger.info(f"✂️ Created {len(chunks)} chunks from {len(pdf_texts)} PDFs")
        return chunks, chunk_metadata
    
    def _split_by_sections(self, text: str) -> List[str]:
        """Split text by sections"""
        # Try to split by common patterns
        patterns = [
            r'\n\d+\.\s+[A-Z]',
            r'\nChapter\s+\d+',
            r'\n\d+\.\d+\s+',
            r'\n[A-Z][A-Z\s]+\n',
        ]
        
        sections = [text]
        
        for pattern in patterns:
            new_sections = []
            for section in sections:
                if len(section) > config.CHUNK_SIZE * 2:
                    split_parts = re.split(pattern, section)
                    new_sections.extend([part for part in split_parts if part.strip()])
                else:
                    new_sections.append(section)
            sections = new_sections
        
        return [s.strip() for s in sections if s.strip()]
    
    def _split_text_by_length(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 1 <= chunk_size:
                current_chunk.append(word)
                current_length += len(word) + 1
            else:
                if current_chunk:
                    chunks.append(' '.join(current_chunk))
                
                # Start new chunk with overlap
                overlap_words = current_chunk[-overlap//5:] if current_chunk else []
                current_chunk = overlap_words + [word]
                current_length = sum(len(w) + 1 for w in current_chunk) - 1
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _get_sample_physics_content(self) -> str:
        """Return sample physics content"""
        return """PHYSICS FUNDAMENTALS

Newton's Laws of Motion:
1. First Law: An object at rest stays at rest, and an object in motion stays in motion unless acted upon by a force.
2. Second Law: Force equals mass times acceleration (F = ma).
3. Third Law: For every action, there is an equal and opposite reaction.

Gravity is a fundamental force that attracts objects with mass toward each other."""
    
    def search_physics_content(self, query: str, k: int = None) -> List[Dict[str, Any]]:
        """Search for relevant physics content"""
        if not self.initialized:
            raise ValueError("RAG engine not initialized")
        
        if k is None:
            k = config.SIMILARITY_TOP_K
        
        # Encode query
        query_embedding = self.embedding_model.encode([query], normalize_embeddings=True)
        query_embedding = query_embedding.astype('float32')
        
        # Search
        distances, indices = self.vector_index.search(query_embedding, k)
        
        # Prepare results
        results = []
        for i, (score, idx) in enumerate(zip(distances[0], indices[0])):
            if 0 <= idx < len(self.documents):
                results.append({
                    'content': self.documents[idx],
                    'metadata': self.doc_metadata[idx] if idx < len(self.doc_metadata) else {},
                    'score': float(score),
                    'rank': i + 1
                })
        
        return results
    
    def get_context_for_query(self, query: str, max_chars: int = 2500) -> str:
        """Get combined context for a query"""
        relevant_docs = self.search_physics_content(query, k=config.SIMILARITY_TOP_K)
        
        if not relevant_docs:
            return "No relevant physics content found in the PDF database."
        
        # Build context
        context_parts = []
        total_chars = 0
        
        for doc in relevant_docs:
            content = doc['content']
            if total_chars + len(content) <= max_chars:
                context_parts.append(content)
                total_chars += len(content) + 2
            else:
                remaining = max_chars - total_chars
                if remaining > 100:
                    context_parts.append(content[:remaining] + "...")
                break
        
        return "\n\n".join(context_parts)
    
    def get_pdf_statistics(self) -> Dict[str, Any]:
        """Get statistics about loaded PDFs"""
        if not self.initialized:
            return {"error": "RAG not initialized"}
        
        # Count unique PDFs
        sources = set()
        for meta in self.doc_metadata:
            if 'source' in meta:
                sources.add(meta['source'])
        
        # Calculate totals
        total_chunks = len(self.documents)
        total_chars = sum(len(doc) for doc in self.documents)
        
        return {
            "pdf_count": len(sources),
            "chunk_count": total_chunks,
            "total_characters": total_chars,
            "average_chunk_size": total_chars // total_chunks if total_chunks > 0 else 0,
            "pdf_sources": list(sources)[:5]
        }