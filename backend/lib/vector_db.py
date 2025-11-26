from chromadb import PersistentClient
from lib.embeddings import generate_embedding
import os

# Load environment variables (already loaded in main.py, but ensure it's available)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Already loaded in main.py or will be loaded manually

client = None
COLLECTION_NAME = "qa_knowledge_base"

def get_client(reset=False):
    """Get ChromaDB client in embedded mode (no Docker required)"""
    global client
    
    if reset or client is None:
        # Reset client if requested or if it doesn't exist
        client = None
        
        # Use persistent client - stores data locally
        # This runs ChromaDB embedded, no Docker needed
        chroma_persist_dir = os.getenv("CHROMA_PERSIST_DIR", os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            "chroma_db"
        ))
        
        # Create directory if it doesn't exist
        os.makedirs(chroma_persist_dir, exist_ok=True)
        
        try:
            # Use PersistentClient for embedded mode (no server needed)
            client = PersistentClient(path=chroma_persist_dir)
            print(f"ChromaDB initialized in embedded mode at: {chroma_persist_dir}")
        except Exception as e:
            error_msg = f"Failed to create ChromaDB client: {e}"
            print(error_msg)
            raise Exception(f"{error_msg}\nChromaDB embedded mode initialization failed.")
    
    return client

async def check_connection():
    """Check if ChromaDB is accessible (embedded mode - always available)"""
    try:
        # In embedded mode, ChromaDB is always accessible once initialized
        test_client = get_client(reset=False)
        
        # Try to list collections - simple check
        try:
            collections = test_client.list_collections()
            # If we can list collections (even if empty), ChromaDB is working
            return True
        except Exception as list_error:
            # In embedded mode, errors are usually not connection-related
            # Log and return True - let actual operations handle errors
            print(f"ChromaDB list_collections warning: {list_error}")
            return True  # Embedded mode doesn't have connection issues
            
    except Exception as e:
        # In embedded mode, initialization errors are rare
        print(f"ChromaDB check exception: {e}")
        # Try to reinitialize
        try:
            test_client = get_client(reset=True)
            return True
        except:
            return False

async def initialize_collection():
    """Initialize or get the collection"""
    try:
        # Get client (embedded mode - no connection needed)
        client = get_client(reset=False)
        
        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "QA Knowledge Base"}
        )
        return collection
    except Exception as error:
        error_str = str(error).lower()
        error_msg = str(error)
        
        # In embedded mode, most errors are not connection-related
        # But handle initialization errors
        if any(keyword in error_str for keyword in [
            "permission", "access", "readonly", "disk", "space"
        ]):
            raise Exception(
                f"ChromaDB storage error: {error_msg}\n"
                "Check disk space and file permissions for the chroma_db directory."
            )
        # Re-raise other errors
        print(f"Failed to initialize collection: {error}")
        raise error

async def add_documents(chunks: list, filename: str):
    """Add documents to the vector database"""
    is_connected = await check_connection()
    if not is_connected:
        raise Exception("ChromaDB connection failed. Please ensure ChromaDB is running.")
    
    try:
        collection = await initialize_collection()
        
        embeddings = []
        for chunk in chunks:
            embedding = await generate_embedding(chunk)
            embeddings.append(embedding)
        
        ids = [f"{filename}_{idx}" for idx in range(len(chunks))]
        metadatas = [{"filename": filename} for _ in chunks]
        
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        
        return len(ids)
    except Exception as error:
        print(f"Failed to add documents: {error}")
        raise error

async def query_similar(query: str, top_k: int = 5):
    """Query similar documents"""
    is_connected = await check_connection()
    if not is_connected:
        raise Exception("ChromaDB connection failed. Please ensure ChromaDB is running.")
    
    try:
        collection = await initialize_collection()
        query_embedding = await generate_embedding(query)
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        if results["documents"] and results["documents"][0]:
            documents = []
            for idx, doc in enumerate(results["documents"][0]):
                if doc:  # Filter out None values
                    documents.append({
                        "text": doc,
                        "metadata": results["metadatas"][0][idx] if results["metadatas"] and results["metadatas"][0] else {},
                        "distance": results["distances"][0][idx] if results["distances"] and results["distances"][0] else 0
                    })
            return documents
        
        return []
    except Exception as error:
        print(f"Failed to query vector DB: {error}")
        raise error
