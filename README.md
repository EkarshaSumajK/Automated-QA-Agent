# Autonomous QA Agent

An AI-powered QA test case and Selenium script generator using FastAPI backend, Streamlit frontend, and RAG pipeline.

## Features

- **Phase 1**: Upload support documents and build a knowledge base using vector embeddings
- **Phase 2**: Generate RAG-grounded test cases using AI agents
- **Phase 3**: Generate Python Selenium scripts using actual HTML selectors

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Streamlit (Python)
- **AI Model**: Google Gemini 2.5 Flash
- **Vector DB**: ChromaDB
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Language**: Python

## Setup Instructions

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file:

```env
GOOGLE_GENERATIVE_AI_API_KEY=your_google_api_key_here
API_BASE_URL=http://localhost:8001
CHROMA_PERSIST_DIR=./chroma_db
```

**Getting Google API Key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to `.env`

### 3. ChromaDB Setup

**No Docker required!** ChromaDB runs in embedded mode (in-process).

The vector database will be stored locally in the `chroma_db/` directory.

No additional setup needed - ChromaDB will initialize automatically when you first build the knowledge base.

### 4. Start the Application

**Option A: Start separately**

Terminal 1 (Backend):
```bash
cd backend
python main.py
```

Terminal 2 (Frontend):
```bash
streamlit run frontend/streamlit_app.py
```

**Option B: Use the run script**

```bash
./run.sh
```

The Streamlit app will open at `http://localhost:8501`

## How to Use

### Phase 1: Build Knowledge Base

1. Navigate to the Upload page in Streamlit
2. Upload support documents (MD, TXT, JSON, PDF, HTML)
3. Click "Upload Files"
4. Click "Build Knowledge Base"
5. Wait for confirmation: "Knowledge Base Built"

### Phase 2: Generate Test Cases

1. Navigate to the Test Cases page in Streamlit
2. Enter a query (default: "Generate positive & negative test cases for the discount code")
3. Click "Generate Test Cases"
4. Review generated test cases with `Grounded_In` citations

### Phase 3: Generate Selenium Scripts

1. Navigate to the Selenium page in Streamlit
2. Select a test case from the dropdown
3. Click "Generate Selenium Script"
4. Review the generated Python Selenium script
5. Script is saved to `python-scripts/` directory

## Example Prompts

### Test Case Generation
- "Generate positive & negative test cases for the discount code"
- "Create test cases for form validation"
- "Generate test cases for shipping options"
- "Test cases for payment processing"

## Example Output

### Test Case Format
```
Test_ID: TC_001
Feature: Discount Code
Test_Scenario: Apply valid discount code SAVE15
Expected_Result: 15% discount applied, total updated
Grounded_In: product_specs.md
```

### Selenium Script
The generated script includes:
- Proper HTML selectors from checkout.html
- WebDriverWait for element visibility
- Assertions for expected results
- Error handling
- Comments explaining each step

## Running Generated Selenium Scripts

1. Install Python dependencies:
```bash
pip install selenium webdriver-manager
```

2. Run the script:
```bash
python python-scripts/test_TC_001.py
```

## Project Structure

```
project/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── agents/
│   │   ├── ingestion_agent.py  # Document processing
│   │   ├── testcases_agent.py  # Test case generation
│   │   └── selenium_agent.py  # Selenium script generation
│   └── lib/
│       ├── parse_docs.py       # Document parsing
│       ├── vector_db.py        # ChromaDB integration
│       ├── embeddings.py       # Embedding generation
│       └── rag.py              # RAG pipeline
├── frontend/
│   └── streamlit_app.py        # Streamlit UI
├── assets/
│   ├── checkout.html           # Example HTML file
│   ├── product_specs.md        # Product specifications
│   ├── ui_ux_guide.txt         # UI/UX guidelines
│   └── api_endpoints.json      # API documentation
├── uploads/                     # Uploaded files
└── python-scripts/              # Generated Selenium scripts
```

## API Endpoints

- `GET /` - API health check
- `GET /health` - Health status
- `POST /api/upload` - Upload files
- `POST /api/build-kb` - Build knowledge base
- `POST /api/generate-testcases` - Generate test cases
- `POST /api/generate-selenium` - Generate Selenium scripts

## Requirements

- Python 3.8+
- Google Gemini API key
- ChromaDB (runs embedded, no Docker needed)

## Notes

- All test cases include `Grounded_In` field referencing source documents
- Selenium scripts use actual selectors from checkout.html
- RAG pipeline retrieves relevant document chunks before generation
- Vector DB stores document embeddings for semantic search
- Uses Google Gemini 2.5 Flash for AI generation

## Troubleshooting

### ChromaDB Storage Error
- Check disk space: ChromaDB stores data in `chroma_db/` directory
- Check file permissions: Ensure write access to the project directory

### Google API Error
Verify your API key in `.env` and check API quota at [Google AI Studio](https://makersuite.google.com/app/apikey)

### File Upload Error
Check file size limits and supported formats

### Backend won't start
- Check if port 8001 is available (ChromaDB uses 8000)
- Verify Python dependencies are installed
- Check `.env` file exists with API key

### Frontend can't connect to backend
- Ensure backend is running on port 8001
- Check `API_BASE_URL` in `.env` matches backend URL (should be http://localhost:8001)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
# Create .env file with GOOGLE_GENERATIVE_AI_API_KEY

# 3. Start backend (ChromaDB runs embedded, no Docker needed)
cd backend && python main.py

# 5. Start frontend (in another terminal)
streamlit run frontend/streamlit_app.py
```
