#!/bin/bash

# Start backend and frontend
echo "🚀 Starting Autonomous QA Agent..."
echo ""
echo "✅ ChromaDB runs in embedded mode (no Docker needed)"
echo ""

echo "Starting FastAPI Backend..."
cd backend
python main.py &
BACKEND_PID=$!

sleep 3

echo "Starting Streamlit Frontend..."
cd ../frontend
streamlit run streamlit_app.py &
FRONTEND_PID=$!

echo ""
echo "✅ Services started!"
echo "   ChromaDB: http://localhost:8000"
echo "   Backend: http://localhost:8001"
echo "   Frontend: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT TERM
wait

