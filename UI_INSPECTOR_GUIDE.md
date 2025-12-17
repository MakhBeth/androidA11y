# Flutter UI Inspector - User Guide

## 🎉 Overview

You now have a **professional UI Inspector** that works with **any Flutter app** (debug or release mode)!

**Access it at:** http://localhost:8080/ui_inspector.html

---

## ✨ Features

### 1. **Visual Inspection**
- See your app's screenshot with clickable overlays
- Click any UI element to inspect its properties
- Hover over elements to highlight them

### 2. **UI Hierarchy Tree**
- Browse all UI elements in a hierarchical tree
- See element types, IDs, and descriptions
- Icons indicate clickable elements (🔘) vs regular elements (📦)

### 3. **Detailed Properties**
For each selected element, view:
- **Identification**: Resource ID, Class, Package, Description, Text
- **Layout**: Position, Size, Bounds
- **State**: Clickable, Enabled, Focusable, Scrollable, etc.

### 4. **Search**
- Search for elements by class name, ID, description, or text
- Matching elements are highlighted in the tree

### 5. **Tools**
- **🔄 Refresh**: Capture new UI state from device
- **👁️ Show Overlays**: Toggle element boundaries
- **📸 Screenshot**: Download the current screenshot

---

## 🚀 How to Use

### **Inspect an Element**

**Method 1: Click on Screenshot**
1. Look at the device screenshot in the center
2. Click on any blue overlay box
3. Properties appear in the right panel

**Method 2: Use the Tree**
1. Browse the UI Hierarchy tree on the left
2. Click any element
3. The element highlights on the screenshot

**Method 3: Search**
1. Type in the search box (e.g., "Button", "home_page", etc.)
2. Matching elements are highlighted
3. Click to inspect

### **Refresh UI State**

When you navigate to a different screen in your app:

```bash
./refresh_ui.sh
```

Then reload the browser page to see the new UI.

---

## 📋 Common Tasks

### **Find All Buttons**
1. Type "Button" in the search box
2. All button elements will be highlighted
3. Click each to see their properties

### **Find Elements by ID**
1. Type the resource ID (e.g., "home_page_title")
2. The element will be highlighted
3. Click to inspect

### **Check Element Positions**
1. Select an element
2. Look at the "Layout" section in properties
3. See Position, Size, and Bounds

### **Find Clickable Elements**
1. Look for elements with 🔘 icon in the tree
2. Or check the "Clickable" property in the State section

---

## 🔧 Advanced Usage

### **Automated Refresh**

Create a script that automatically refreshes when you change screens:

```bash
while true; do
  ./refresh_ui.sh
  sleep 5
done
```

### **Export Element Data**

The UI data is stored in `ui_data.json`. You can:
- Parse it with scripts
- Use it for automated testing
- Generate reports

### **Custom Filtering**

Edit `parse_ui.py` to customize which elements are shown:
- Filter by package name
- Show only clickable elements
- Include/exclude certain classes

---

## 🆚 Comparison with Other Tools

| Feature | This Inspector | Flutter DevTools |
|---------|---------------|------------------|
| Works without debug mode | ✅ | ❌ |
| Shows Flutter widgets | ❌ | ✅ |
| Shows native Android views | ✅ | ❌ |
| Visual overlay | ✅ | ✅ |
| Free/Local | ✅ | ✅ |
| Works offline | ✅ | ✅ |

---

## 🐛 Troubleshooting

### **No elements showing**
- Make sure your device is connected: `adb devices`
- Run `./refresh_ui.sh` to capture fresh data
- Check that your app is in the foreground

### **Screenshot is black**
- Some apps block screenshots for security
- Try enabling "Allow screenshots" in developer options

### **Overlays don't match screenshot**
- The UI might have changed between capture and display
- Run `./refresh_ui.sh` again

### **Can't find an element**
- Some Flutter elements render as a single Android View
- Try clicking on the general area to see parent containers
- Use the tree view to browse all elements

---

## 📚 Files Created

- `ui_inspector.html` - Main inspector interface
- `parse_ui.py` - XML to JSON parser
- `refresh_ui.sh` - Refresh script
- `ui_data.json` - Current UI data
- `screen.png` - Current screenshot

---

## 🎯 Next Steps

1. **Open the inspector**: http://localhost:8080/ui_inspector.html
2. **Navigate your app** to different screens
3. **Run `./refresh_ui.sh`** to capture each screen
4. **Inspect elements** to understand your app's structure

---

## 💡 Tips

- **Use search** to quickly find elements
- **Toggle overlays** off to see the screenshot clearly
- **Refresh often** when navigating the app
- **Check the State properties** to find interactive elements
- **Use resource IDs** for reliable element identification

Enjoy inspecting your Flutter app! 🚀
