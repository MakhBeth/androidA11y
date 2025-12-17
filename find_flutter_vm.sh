#!/bin/bash

echo "🔍 Searching for Flutter VM Service URL..."
echo "Make sure your Flutter app is running on the device!"
echo ""

# Clear logcat and wait for new logs
adb logcat -c
echo "✅ Logs cleared. Waiting for VM Service URL..."
echo "📱 Please launch or hot-restart your Flutter app now..."
echo ""

# Monitor logcat for VM service URL
adb logcat | grep --line-buffered -i "vm service\|observatory\|devtools" | while read line; do
    echo "$line"
    if echo "$line" | grep -q "http://"; then
        echo ""
        echo "✅ Found VM Service URL above!"
        echo "Copy the URL and paste it into DevTools at http://127.0.0.1:9100"
        break
    fi
done
