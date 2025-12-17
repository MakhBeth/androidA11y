#!/bin/bash

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting Android Accessibility Inspector..."
echo ""
echo "📂 Working directory: $SCRIPT_DIR"
echo "🌐 Server: http://localhost:8080"
echo ""

# Check if port 8080 is already in use
if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 8080 is already in use. Stopping existing server..."
    lsof -ti:8080 | xargs kill -9 2>/dev/null
    sleep 1
fi

echo "✅ Starting web server on port 8080..."
python3 -m http.server 8080 &

sleep 2

echo ""
echo "✅ Server started successfully!"
echo ""
echo "📱 Inspector URL: http://localhost:8080/ui_inspector_v2.html"
echo ""
echo "💡 Quick commands:"
echo "   ./refresh_ui.sh          - Refresh UI and run accessibility check"
echo "   python3 wcag_inspector.py - Run accessibility check only"
echo ""
echo "📚 Documentation:"
echo "   README.md                           - Quick start"
echo "   ACCESSIBILITY_INSPECTOR_GUIDE.md    - Full guide"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Open browser
open "http://localhost:8080/ui_inspector_v2.html"

# Wait for user to stop
wait
