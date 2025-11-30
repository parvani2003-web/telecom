import os
from pathlib import Path
try:
    from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, load_index_from_storage
    from llama_index.core.node_parser import SimpleNodeParser
    from llama_index.embeddings.openai import OpenAIEmbedding
    try:
        from llama_index.vector_stores.faiss import FaissVectorStore
    except ImportError:
        # Fallback for different package structure
        try:
            from llama_index_vector_stores_faiss import FaissVectorStore
        except ImportError:
            FaissVectorStore = None
except ImportError:
    # Fallback for older llama-index versions
    from llama_index import SimpleDirectoryReader, VectorStoreIndex, StorageContext, load_index_from_storage
    from llama_index.node_parser import SimpleNodeParser
    from llama_index.embeddings import OpenAIEmbedding
    FaissVectorStore = None

import faiss
from config.config import DOCUMENTS_PATH, VECTOR_STORE_PATH, CHUNK_SIZE, CHUNK_OVERLAP

def load_documents():
    """Load documents from the documents directory"""
    if not DOCUMENTS_PATH.exists():
        print(f"Documents path {DOCUMENTS_PATH} does not exist")
        return []
    
    reader = SimpleDirectoryReader(str(DOCUMENTS_PATH))
    documents = reader.load_data()
    print(f"Loaded {len(documents)} documents")
    return documents

def create_vector_index():
    """Create or load FAISS vector index"""
    index_file = VECTOR_STORE_PATH / "index.faiss"
    docstore_file = VECTOR_STORE_PATH / "docstore.json"
    
    # Check if index already exists
    if index_file.exists() and docstore_file.exists():
        try:
            print("Loading existing vector index...")
            storage_context = StorageContext.from_defaults(persist_dir=str(VECTOR_STORE_PATH))
            index = load_index_from_storage(storage_context)
            print("Vector index loaded successfully")
            return index
        except Exception as e:
            print(f"Error loading existing index: {e}")
            print("Creating new index...")
    
    # Create new index
    print("Creating new vector index...")
    documents = load_documents()
    
    if not documents:
        print("No documents found to index")
        return None
    
    # Create index with FAISS if available, otherwise use default
    if FaissVectorStore is not None:
        try:
            # Create FAISS index
            d = 1536  # dimension for OpenAI embeddings
            faiss_index = faiss.IndexFlatL2(d)
            
            # Create vector store
            vector_store = FaissVectorStore(faiss_index=faiss_index)
            storage_context = StorageContext.from_defaults(vector_store=vector_store)
            
            # Create index
            index = VectorStoreIndex.from_documents(
                documents,
                storage_context=storage_context,
            )
            
            # Persist index
            index.storage_context.persist(persist_dir=str(VECTOR_STORE_PATH))
            
            print(f"FAISS vector index created and saved to {VECTOR_STORE_PATH}")
            return index
        except Exception as e:
            print(f"Error creating FAISS index: {e}")
            print("Falling back to default vector store...")
    
    # Fallback to default vector store
    try:
        index = VectorStoreIndex.from_documents(documents)
        index.storage_context.persist(persist_dir=str(VECTOR_STORE_PATH))
        print(f"Default vector index created and saved to {VECTOR_STORE_PATH}")
        return index
    except Exception as e:
        print(f"Error creating vector index: {e}")
        return None

if __name__ == "__main__":
    # Test document loading
    docs = load_documents()
    print(f"Loaded {len(docs)} documents")
    
    # Create vector index
    index = create_vector_index()
    if index:
        print("Vector index creation successful")
