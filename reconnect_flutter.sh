#!/bin/bash

echo "🔄 Restarting Flutter app connection..."
echo ""

# Kill any existing port forwards
echo "Clearing existing port forwards..."
adb forward --remove-all

# Clear logs
adb logcat -c

echo "✅ Ready! Please restart your Flutter app now..."
echo "Waiting for VM Service URL..."
echo ""

# Wait for new VM service URL
adb logcat | grep --line-buffered -i "vm service" | while read line; do
    echo "$line"
    
    # Extract the URL
    if echo "$line" | grep -q "http://"; then
        URL=$(echo "$line" | grep -oP 'http://[0-9.:]+/[^/]+/' | head -1)
        PORT=$(echo "$URL" | grep -oP '(?<=:)[0-9]+(?=/)')
        
        echo ""
        echo "✅ Found VM Service URL: $URL"
        echo "Setting up port forwarding for port $PORT..."
        
        adb forward tcp:$PORT tcp:$PORT
        
        echo "✅ Port forwarding set up!"
        echo ""
        echo "🌐 Opening DevTools with connection..."
        
        # URL encode the VM service URL
        ENCODED_URL=$(echo "$URL" | sed 's/:/%3A/g' | sed 's/\//%2F/g')
        open "http://127.0.0.1:9100/?uri=$URL"
        
        echo "✅ DevTools should now connect automatically!"
        break
    fi
done
