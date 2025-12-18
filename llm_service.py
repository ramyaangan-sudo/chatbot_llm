# llm_service.py - LOCAL MODEL VERSION (Works on CPU)
import logging
import time
from typing import Dict, Any
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch

from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalLLMService:
    """Local LLM service that runs entirely on CPU - no API needed"""
    
    def __init__(self):
        self.pipeline = None
        self.tokenizer = None
        self.model = None
        self.initialized = False
        
    def initialize(self):
        """Initialize local model (CPU optimized)"""
        logger.info(f"🚀 Initializing Local LLM Service...")
        logger.info(f"📦 Model: {config.LOCAL_MODEL_NAME}")
        
        start_time = time.time()
        
        try:
            # ====================== LOAD MODEL ======================
            logger.info("📥 Loading model and tokenizer...")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                config.LOCAL_MODEL_NAME,
                trust_remote_code=True
            )
            
            # Add padding token if missing
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model with CPU optimization
            self.model = AutoModelForCausalLM.from_pretrained(
                config.LOCAL_MODEL_NAME,
                torch_dtype=torch.float32,  # Use float32 for CPU
                device_map="cpu",  # Force CPU usage
                trust_remote_code=True,
                low_cpu_mem_usage=True  # Optimize memory
            )
            
            # ====================== CREATE PIPELINE ======================
            logger.info("🔧 Creating text generation pipeline...")
            
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1,  # CPU
                max_new_tokens=350,  # Shorter for faster responses
                temperature=0.3,  # Lower for more factual responses
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.pad_token_id
            )
            
            # ====================== TEST MODEL ======================
            logger.info("🧪 Testing model...")
            test_result = self._generate_text("Hello, physics!")
            logger.info(f"✅ Model test response: '{test_result[:50]}...'")
            
            self.initialized = True
            elapsed_time = time.time() - start_time
            logger.info(f"🎉 Local LLM Service initialized in {elapsed_time:.1f} seconds")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize local model: {e}")
            logger.info("🔄 Trying fallback to simpler model...")
            self._initialize_fallback()
    
    def _initialize_fallback(self):
        """Initialize with a simpler fallback model"""
        try:
            logger.info("🔄 Loading fallback model: google/flan-t5-small")
            
            from transformers import T5ForConditionalGeneration, T5Tokenizer
            
            self.tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-small")
            self.model = T5ForConditionalGeneration.from_pretrained(
                "google/flan-t5-small",
                torch_dtype=torch.float32,
                device_map="cpu"
            )
            
            self.pipeline = pipeline(
                "text2text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1
            )
            
            self.initialized = True
            logger.info("✅ Fallback model loaded successfully")
            
        except Exception as e:
            logger.error(f"❌ Fallback also failed: {e}")
            raise ValueError("Could not initialize any local model")
    
    def _generate_text(self, prompt: str) -> str:
        """Generate text from prompt"""
        if not self.pipeline:
            raise ValueError("Pipeline not initialized")
        
        try:
            result = self.pipeline(
                prompt,
                max_new_tokens=200,
                temperature=0.3,
                do_sample=True
            )
            
            if isinstance(result, list) and len(result) > 0:
                if isinstance(result[0], dict) and 'generated_text' in result[0]:
                    return result[0]['generated_text']
                elif isinstance(result[0], str):
                    return result[0]
            
            return str(result)
            
        except Exception as e:
            logger.error(f"Text generation error: {e}")
            return f"Error: {str(e)}"
    
    def generate_explanation(self, question: str, context: str) -> Dict[str, Any]:
        """Generate physics explanation using local model"""
        if not self.initialized:
            raise ValueError("LLM service not initialized")
        
        try:
            # ====================== CREATE PROMPT ======================
            prompt = f"""You are Nova, an expert physics tutor for NOVYA Education Platform.

PHYSICS CONTEXT FROM PDF DATABASE:
{context[:1200]}

STUDENT'S QUESTION: {question}

Instructions:
1. Answer based ONLY on the context provided above
2. If context doesn't contain answer, say: "The provided physics materials don't cover this specifically, but generally..."
3. Explain in simple, clear language
4. Use bullet points or numbered lists if helpful
5. Keep response under 300 words

Nova's response:"""
            
            # ====================== GENERATE RESPONSE ======================
            logger.info(f"🧠 Generating answer for: '{question[:50]}...'")
            
            generated_text = self._generate_text(prompt)
            
            # Extract just the response (remove the prompt if present)
            if generated_text.startswith(prompt):
                response = generated_text[len(prompt):].strip()
            else:
                response = generated_text
            
            # Clean up response
            response = self._clean_response(response)
            
            # ====================== RETURN RESULT ======================
            return {
                "explanation": response,
                "question": question,
                "context_used": context[:250] + "..." if len(context) > 250 else context,
                "model": config.LOCAL_MODEL_NAME,
                "success": True,
                "response_time": "local"
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating explanation: {e}")
            return {
                "explanation": f"I apologize, but I encountered an error while generating the response.",
                "question": question,
                "error": str(e),
                "model": config.LOCAL_MODEL_NAME,
                "success": False
            }
    
    def _clean_response(self, text: str) -> str:
        """Clean up generated response"""
        # Remove any incomplete sentences at the end
        sentences = text.split('. ')
        if len(sentences) > 1 and len(sentences[-1]) < 10:
            text = '. '.join(sentences[:-1]) + '.'
        
        # Ensure it ends with punctuation
        if text and text[-1] not in ['.', '!', '?', ':']:
            text += '.'
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    def generate_quiz(self, topic: str, difficulty: str = "medium") -> Dict[str, Any]:
        """Generate physics quiz using local model"""
        try:
            prompt = f"""Create a {difficulty} difficulty physics quiz question about {topic}.

Format exactly as:
QUESTION: [The question here]
OPTIONS:
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]
ANSWER: [Correct letter only: A, B, C, or D]
EXPLANATION: [Brief explanation]"""

            generated_text = self._generate_text(prompt)
            
            return {
                "quiz": generated_text,
                "topic": topic,
                "difficulty": difficulty,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating quiz: {e}")
            return {
                "quiz": f"Error generating quiz: {str(e)}",
                "topic": topic,
                "error": str(e),
                "success": False
            }