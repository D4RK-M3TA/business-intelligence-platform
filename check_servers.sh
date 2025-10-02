#!/bin/bash

echo "🔍 Checking Enhanced NLQ Chatbot Server Status..."
echo ""

# Check Django backend
echo "📊 Django Backend Server:"
if pgrep -f "python3 manage.py runserver" > /dev/null; then
    echo "   ✅ Running on http://localhost:8000"
    # Test the API
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/chatbot/nlq/examples/ | grep -q "200"; then
        echo "   ✅ API responding correctly"
    else
        echo "   ⚠️  API not responding"
    fi
else
    echo "   ❌ Not running"
    echo "   💡 Start with: cd backend && python3 manage.py runserver 8000"
fi

echo ""

# Check React frontend
echo "🌐 React Frontend Server:"
if pgrep -f "react-scripts start" > /dev/null; then
    echo "   ✅ Running on http://localhost:3000"
    # Test the proxy
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/v1/chatbot/nlq/examples/ | grep -q "200"; then
        echo "   ✅ Proxy working correctly"
    else
        echo "   ⚠️  Proxy not working"
    fi
else
    echo "   ❌ Not running"
    echo "   💡 Start with: cd frontend && DANGEROUSLY_DISABLE_HOST_CHECK=true npm start"
fi

echo ""
echo "🚀 Quick Test:"
echo "   Backend:  curl http://localhost:8000/api/v1/chatbot/nlq/examples/"
echo "   Frontend: curl http://localhost:3000/api/v1/chatbot/nlq/examples/"
