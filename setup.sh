#!/bin/bash

echo "🚀 Setting up Autonomous QA Agent..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Note: ChromaDB runs in embedded mode, no Docker needed
echo "✅ ChromaDB will run in embedded mode (no Docker required)"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env from template..."
    cat > .env << EOF
GOOGLE_GENERATIVE_AI_API_KEY=your_google_api_key_here
API_BASE_URL=http://localhost:8001
CHROMA_PERSIST_DIR=./chroma_db
EOF
    echo "⚠️  Please update .env with your Google Gemini API key!"
    echo "   Get your key at: https://makersuite.google.com/app/apikey"
else
    echo "✅ .env already exists"
fi

# Create uploads directory
mkdir -p uploads
mkdir -p python-scripts

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your GOOGLE_GENERATIVE_AI_API_KEY"
echo "   Get your key at: https://makersuite.google.com/app/apikey"
echo "2. Start backend: cd backend && python main.py"
echo "3. Start frontend: streamlit run frontend/streamlit_app.py"
echo "4. Open http://localhost:8501"
echo ""
echo "Note: ChromaDB runs in embedded mode - no Docker needed!"
