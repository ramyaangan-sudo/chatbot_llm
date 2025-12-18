# test_pdfs.py
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from rag_engine import PhysicsRAGEngine
from config import config

def test_pdf_processing():
    print("🧪 Testing PDF Processing")
    print("=" * 50)
    
    # Check PDF folder
    pdf_path = Path(config.PHYSICS_DATA_PATH)
    print(f"📁 PDF Folder: {pdf_path.absolute()}")
    
    if not pdf_path.exists():
        print("❌ PDF folder not found. Creating...")
        pdf_path.mkdir(parents=True, exist_ok=True)
    
    # List PDFs
    pdf_files = list(pdf_path.glob("*.pdf"))
    print(f"📚 Found {len(pdf_files)} PDF files:")
    
    for i, pdf in enumerate(pdf_files, 1):
        print(f"  {i}. {pdf.name} ({pdf.stat().st_size / 1024:.1f} KB)")
    
    if not pdf_files:
        print("\n⚠️ No PDFs found. Please add your physics PDFs to:")
        print(f"   {pdf_path.absolute()}")
        print("\nCreating sample text file...")
        
        # Create sample file
        sample_path = pdf_path / "sample_physics.txt"
        with open(sample_path, 'w') as f:
            f.write("Physics Fundamentals\n\n")
            f.write("Newton's Laws:\n1. First Law\n2. Second Law\n3. Third Law\n")
    
    print("\n" + "=" * 50)
    print("🚀 Initializing RAG Engine...")
    
    try:
        engine = PhysicsRAGEngine()
        engine.initialize()
        
        stats = engine.get_pdf_statistics()
        print("✅ RAG Engine Initialized!")
        print(f"\n📊 Statistics:")
        print(f"   PDF Count: {stats.get('pdf_count', 0)}")
        print(f"   Chunk Count: {stats.get('chunk_count', 0)}")
        print(f"   Total Characters: {stats.get('total_characters', 0):,}")
        
        # Test search
        print(f"\n🔍 Test Search:")
        results = engine.search_physics_content("newton", k=2)
        print(f"   Found {len(results)} results for 'newton'")
        if results:
            source = results[0]['metadata'].get('source', 'unknown')
            print(f"   First from: {source}")
        
        print("\n" + "=" * 50)
        print("🎉 PDF processing successful!")
        print("📡 Run: python main.py")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_pdf_processing()