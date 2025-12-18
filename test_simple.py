# test_simple.py
print("Testing imports...")
try:
    from rag_engine import PhysicsRAGEngine
    print("✅ rag_engine imports OK")
    
    from llm_service import GeminiLLMService
    print("✅ llm_service imports OK")
    
    from config import config
    print("✅ config imports OK")
    
    print("\n✅ All imports successful!")
    print("Now run: python main.py")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nCheck if all files exist in gan_demo folder:")
    print("1. main.py")
    print("2. rag_engine.py")
    print("3. llm_service.py")
    print("4. config.py")
except Exception as e:
    print(f"❌ Error: {e}")