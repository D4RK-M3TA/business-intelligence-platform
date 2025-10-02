#!/bin/bash

# Start Enhanced NLQ Chatbot Servers
echo "Starting Enhanced NLQ Chatbot Servers..."

# Kill any existing servers
echo "Stopping existing servers..."
pkill -f "python3 manage.py runserver"
pkill -f "react-scripts start"
sleep 2

# Start Django backend server
echo "Starting Django backend server on port 8000..."
cd "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend"
python3 manage.py runserver 8000 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start React frontend server
echo "Starting React frontend server on port 3000..."
cd "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/frontend"
DANGEROUSLY_DISABLE_HOST_CHECK=true npm start &
FRONTEND_PID=$!

echo ""
echo "✅ Both servers are starting up!"
echo "📊 Backend API: http://localhost:8000"
echo "🌐 Frontend UI: http://localhost:3000"
echo ""
echo "To stop the servers, run:"
echo "pkill -f 'python3 manage.py runserver'"
echo "pkill -f 'react-scripts start'"
echo ""
echo "Or press Ctrl+C to stop this script"

# Wait for user to stop
wait
