#!/bin/bash

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "🔄 Refreshing UI Inspector..."

# Capture new UI dump
echo "📱 Capturing UI hierarchy..."
adb shell uiautomator dump
adb pull /sdcard/window_dump.xml window_dump.xml

# Capture new screenshot
echo "📸 Taking screenshot..."
adb exec-out screencap -p > screen.png

# Parse UI data
echo "⚙️  Parsing UI data..."
python3 parse_ui.py

# Run WCAG accessibility check
echo "♿ Running accessibility check..."
python3 wcag_inspector.py

echo "✅ UI Inspector refreshed!"
echo "🌐 Reload http://localhost:8080/ui_inspector_v2.html to see changes"
