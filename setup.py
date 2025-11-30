"""
Setup script for Telecom Assistant
Run this after installing requirements to verify everything is configured correctly
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if required environment variables are set"""
    print("=" * 60)
    print("STEP 1: Checking Environment Variables")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found!")
        print("   Please create a .env file with:")
        print("   OPENAI_API_KEY=your_api_key_here")
        return False
    else:
        print(f"✅ OPENAI_API_KEY found (starts with: {api_key[:10]}...)")
        return True

def check_database():
    """Check database connection"""
    print("\n" + "=" * 60)
    print("STEP 2: Checking Database Connection")
    print("=" * 60)
    
    try:
        from utils.database import test_connection
        if test_connection():
            print("✅ Database connection successful")
            return True
        else:
            print("❌ Database connection failed")
            return False
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False

def check_documents():
    """Check if documents exist"""
    print("\n" + "=" * 60)
    print("STEP 3: Checking Documents")
    print("=" * 60)
    
    docs_path = Path("data/documents")
    if not docs_path.exists():
        print(f"❌ Documents directory not found: {docs_path}")
        return False
    
    doc_files = list(docs_path.glob("*.md"))
    if not doc_files:
        print(f"⚠️  No markdown files found in {docs_path}")
        return False
    
    print(f"✅ Found {len(doc_files)} documents:")
    for doc in doc_files:
        print(f"   - {doc.name}")
    return True

def initialize_vector_store():
    """Initialize vector store"""
    print("\n" + "=" * 60)
    print("STEP 4: Initializing Vector Store")
    print("=" * 60)
    
    try:
        from utils.document_loader import create_vector_index
        print("Creating vector index (this may take a minute)...")
        index = create_vector_index()
        if index:
            print("✅ Vector store initialized successfully")
            return True
        else:
            print("⚠️  Vector store initialization failed (will use SQL fallback)")
            return True  # Not critical
    except Exception as e:
        print(f"⚠️  Error initializing vector store: {e}")
        print("   The application will still work with SQL fallback")
        return True  # Not critical

def check_imports():
    """Check if all required packages are importable"""
    print("\n" + "=" * 60)
    print("STEP 5: Checking Required Packages")
    print("=" * 60)
    
    packages = {
        "langchain": "LangChain",
        "langchain_openai": "LangChain OpenAI",
        "langchain_community": "LangChain Community",
        "langgraph": "LangGraph",
        "crewai": "CrewAI",
        "autogen_agentchat": "AutoGen",  # Fixed import name
        "llama_index": "LlamaIndex",
        "streamlit": "Streamlit",
        "sqlalchemy": "SQLAlchemy",
        "pandas": "Pandas",
        "openai": "OpenAI",
    }
    
    all_ok = True
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - not installed")
            all_ok = False
    
    # Check FAISS separately as it's optional
    try:
        import faiss
        print(f"✅ FAISS (vector database)")
    except ImportError:
        print(f"⚠️  FAISS - not installed (optional, will use default vector store)")
    
    return all_ok

def main():
    """Run all setup checks"""
    print("\n" + "=" * 60)
    print("TELECOM ASSISTANT SETUP")
    print("=" * 60)
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    checks = []
    
    # Run checks
    checks.append(("Imports", check_imports()))
    checks.append(("Environment", check_environment()))
    checks.append(("Database", check_database()))
    checks.append(("Documents", check_documents()))
    
    # Only initialize vector store if previous checks passed
    if all(result for _, result in checks):
        checks.append(("Vector Store", initialize_vector_store()))
    
    # Summary
    print("\n" + "=" * 60)
    print("SETUP SUMMARY")
    print("=" * 60)
    
    for check_name, result in checks:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{check_name}: {status}")
    
    if all(result for _, result in checks):
        print("\n" + "=" * 60)
        print("✅ Setup completed successfully!")
        print("=" * 60)
        print("\nYou can now run the application with:")
        print("   streamlit run app.py")
        return 0
    else:
        print("\n" + "=" * 60)
        print("⚠️  Setup completed with warnings")
        print("=" * 60)
        print("\nPlease fix the issues above before running the application.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
