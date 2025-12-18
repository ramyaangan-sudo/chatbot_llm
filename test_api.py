# test_api.py
import requests
import time

def test_api():
    print("🧪 Testing NOVYA Physics API")
    print("=" * 50)
    
    # Wait for server
    print("⏳ Waiting for server...")
    time.sleep(2)
    
    base_url = "http://localhost:8000"
    
    # Test 1: Health
    print("\n1. Testing health endpoint:")
    try:
        resp = requests.get(f"{base_url}/health", timeout=10)
        health = resp.json()
        print(f"   ✅ Status: {resp.status_code}")
        print(f"   📊 RAG: {health['rag_initialized']}")
        print(f"   🤖 LLM: {health['llm_initialized']}")
        print(f"   🧠 Model: {health['model']}")
        print(f"   📚 Documents: {health['documents']}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return
    
    # Test 2: List PDFs
    print("\n2. Listing PDFs:")
    try:
        resp = requests.get(f"{base_url}/list-pdfs", timeout=10)
        pdfs = resp.json()
        print(f"   ✅ Found {pdfs['count']} PDFs")
        for pdf in pdfs['pdfs']:
            print(f"   📄 {pdf['name']} ({pdf['size_kb']} KB)")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Test 3: Search
    print("\n3. Searching physics content:")
    try:
        resp = requests.get(f"{base_url}/search/newton", timeout=10)
        data = resp.json()
        print(f"   ✅ Found {data['count']} results")
        if data['results']:
            print(f"   📝 First result: {data['results'][0]['content'][:80]}...")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Test 4: Ask question
    print("\n4. Asking physics question:")
    questions = ["Explain Newton's laws", "What is gravity?"]
    
    for q in questions:
        try:
            resp = requests.post(
                f"{base_url}/ask",
                json={"question": q},
                timeout=15
            )
            data = resp.json()
            
            if data.get('success', False):
                print(f"   ✅ '{q[:30]}...' - Success!")
                print(f"      Model: {data.get('model', 'Unknown')}")
                print(f"      Answer: {data['explanation'][:80]}...")
            else:
                print(f"   ⚠️ '{q[:30]}...' - API Error")
                print(f"      Error: {data.get('error', 'Unknown')[:60]}...")
                
        except Exception as e:
            print(f"   ❌ '{q[:30]}...' - Exception: {str(e)[:60]}...")
    
    # Test 5: Generate quiz
    print("\n5. Generating quiz:")
    try:
        resp = requests.post(
            f"{base_url}/quiz",
            json={"topic": "gravity", "difficulty": "medium"},
            timeout=10
        )
        data = resp.json()
        
        if data.get('success', False):
            print(f"   ✅ Quiz generated on '{data['topic']}'")
            print(f"   📝 {data['quiz'][:100]}...")
        else:
            print(f"   ⚠️ Quiz generation failed")
            
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Testing complete!")
    print(f"🌐 API: {base_url}")
    print(f"📖 Docs: {base_url}/docs")
    print("=" * 50)

if __name__ == "__main__":
    test_api()