from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
import sys

# Load environment variables from .env file
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(backend_dir)
env_path = os.path.join(project_root, '.env')

try:
    from dotenv import load_dotenv
    # Look for .env in project root (parent of backend directory)
    load_dotenv(env_path)
    # Also try loading from backend directory
    load_dotenv(os.path.join(backend_dir, '.env'))
except ImportError:
    # Fallback: manually parse .env file if python-dotenv not available
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    os.environ[key] = value

# Add backend directory to path for imports
sys.path.insert(0, backend_dir)

from agents.ingestion_agent import IngestionAgent
from agents.testcases_agent import TestCaseAgent
from agents.selenium_agent import SeleniumAgent
from lib.vector_db import initialize_collection

app = FastAPI(title="Autonomous QA Agent API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Streamlit URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class BuildKBRequest(BaseModel):
    file_paths: List[str]

class GenerateTestCasesRequest(BaseModel):
    query: str

class GenerateSeleniumRequest(BaseModel):
    test_case: dict

@app.get("/")
async def root():
    return {"message": "Autonomous QA Agent API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload files for knowledge base building"""
    try:
        upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        
        uploaded_files = []
        for file in files:
            # Generate unique filename to avoid conflicts
            import uuid
            file_ext = os.path.splitext(file.filename)[1]
            unique_filename = f"{uuid.uuid4().hex}{file_ext}"
            file_path = os.path.join(upload_dir, unique_filename)
            
            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)
            
            uploaded_files.append({
                "filename": file.filename,
                "path": file_path,
                "size": len(content)
            })
        
        return JSONResponse({
            "success": True,
            "files": uploaded_files
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chromadb-health")
async def check_chromadb_health():
    """Check ChromaDB connection status (embedded mode)"""
    try:
        from lib.vector_db import check_connection, get_client
        is_connected = await check_connection()
        if is_connected:
            client = get_client()
            persist_dir = os.getenv("CHROMA_PERSIST_DIR", os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 
                "chroma_db"
            ))
            return {
                "status": "healthy", 
                "message": "ChromaDB is running in embedded mode",
                "mode": "embedded",
                "persist_dir": persist_dir
            }
        else:
            return {
                "status": "unhealthy",
                "message": "ChromaDB initialization failed",
                "mode": "embedded"
            }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "mode": "embedded"
        }

@app.post("/api/build-kb")
async def build_knowledge_base(request: BuildKBRequest):
    """Build knowledge base from uploaded files"""
    try:
        await initialize_collection()
        
        agent = IngestionAgent()
        results = await agent.process_multiple_files(request.file_paths)
        
        # Ensure results is a list
        if not isinstance(results, list):
            results = list(results) if results else []
        
        total_chunks = sum(r.get("chunks", 0) for r in results)
        success_count = sum(1 for r in results if r.get("success", False))
        
        return {
            "success": True,
            "message": "Knowledge Base Built",
            "results": results,
            "summary": {
                "totalFiles": len(results),
                "successfulFiles": success_count,
                "totalChunks": total_chunks
            }
        }
    except Exception as e:
        error_msg = str(e)
        error_lower = error_msg.lower()
        
        # Check if it's a ChromaDB error
        if any(keyword in error_lower for keyword in [
            "chromadb", "storage", "permission", "disk", "space"
        ]):
            raise HTTPException(
                status_code=503,
                detail={
                    "error": "ChromaDB Error",
                    "message": error_msg,
                    "mode": "embedded",
                    "instructions": "Check disk space and file permissions for chroma_db directory"
                }
            )
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-testcases")
async def generate_test_cases(request: GenerateTestCasesRequest):
    """Generate test cases using RAG"""
    try:
        agent = TestCaseAgent()
        test_cases = await agent.generate_test_cases(request.query)
        
        return {
            "success": True,
            "testCases": test_cases,
            "count": len(test_cases)
        }
    except Exception as e:
        error_msg = str(e)
        # Check if it's a ChromaDB connection error
        if "ChromaDB" in error_msg or "chromadb" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail={
                    "error": "ChromaDB Connection Failed",
                    "message": error_msg,
                    "instructions": "Please start ChromaDB: docker run -p 8000:8000 chromadb/chroma"
                }
            )
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-selenium")
async def generate_selenium(request: GenerateSeleniumRequest):
    """Generate Selenium script for a test case"""
    try:
        agent = SeleniumAgent()
        checkout_html_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "assets",
            "checkout.html"
        )
        
        script = await agent.generate_selenium_script(
            request.test_case,
            checkout_html_path if os.path.exists(checkout_html_path) else None
        )
        
        # Save script
        scripts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "python-scripts")
        os.makedirs(scripts_dir, exist_ok=True)
        
        test_id = request.test_case.get("Test_ID", f"test_{int(__import__('time').time())}")
        script_path = os.path.join(scripts_dir, f"test_{test_id}.py")
        
        with open(script_path, "w") as f:
            f.write(script)
        
        return {
            "success": True,
            "script": script,
            "scriptPath": script_path
        }
    except Exception as e:
        error_msg = str(e)
        # Provide more helpful error messages
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            raise HTTPException(
                status_code=504,
                detail={
                    "error": "Script Generation Timeout",
                    "message": "The script generation is taking too long. This may be due to API rate limits or large content.",
                    "suggestions": [
                        "Try again in a few moments",
                        "Check your Google Gemini API quota",
                        "Verify your internet connection"
                    ]
                }
            )
        elif "GOOGLE_GENERATIVE_AI_API_KEY" in error_msg or "API key" in error_msg.lower():
            raise HTTPException(
                status_code=401,
                detail={
                    "error": "API Key Error",
                    "message": error_msg,
                    "suggestions": [
                        "Verify your GOOGLE_GENERATIVE_AI_API_KEY is set in .env",
                        "Check that the API key is valid"
                    ]
                }
            )
        else:
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "Script Generation Failed",
                    "message": error_msg
                }
            )

if __name__ == "__main__":
    # Use port 8001 to avoid conflict with ChromaDB on port 8000
    port = int(os.getenv("API_PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)

