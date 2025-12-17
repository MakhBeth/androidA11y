# WCAG Checks - Complete List

## ✅ Now Checking 9 WCAG Requirements!

We've added **Color Contrast** and **Text Sizing** checks to the inspector!

---

## 📋 All WCAG Checks

### **1. WCAG 2.5.5 - Target Size (Level AAA)** ✅
- **What**: Touch targets must be at least 44×44 pixels
- **Why**: Ensures buttons/interactive elements are large enough to tap
- **How We Check**: Measure width and height of all clickable elements
- **Type**: **Error** if fails

### **2. WCAG 1.1.1 - Non-text Content (Level A)** ✅
- **What**: Images and icons must have text alternatives
- **Why**: Screen readers need descriptions to convey meaning
- **How We Check**: Verify ImageView and Icon elements have content-desc
- **Type**: **Error** if fails

### **3. WCAG 4.1.2 - Name, Role, Value (Level A)** ✅
- **What**: Interactive elements must have accessible names
- **Why**: Users need to know what controls do
- **How We Check**: Verify all clickable/focusable elements have content-desc or text
- **Type**: **Error** if fails

### **4. WCAG 2.4.7 - Focus Visible (Level AA)** ✅
- **What**: Clickable elements should be focusable
- **Why**: Keyboard navigation requires focus indicators
- **How We Check**: Verify clickable elements are also focusable
- **Type**: **Warning** if fails

### **5. WCAG 1.3.1 - Info and Relationships (Level A)** ✅
- **What**: Proper semantic structure
- **Why**: Semantic widgets convey meaning better than generic Views
- **How We Check**: Look for use of Button vs generic View with click handlers
- **Type**: **Warning** if fails

### **6. Content Description Quality (Best Practice)** ✅
- **What**: Descriptions should be clear and concise
- **Why**: Generic terms like "button" don't help users
- **How We Check**: 
  - Detect generic descriptions ("button", "image", "click here")
  - Flag overly long descriptions (>100 characters)
- **Type**: **Warning** if fails

### **7. WCAG 4.1.2 - State Information (Level A)** ✅
- **What**: Checkable elements must communicate their state
- **Why**: Users need to know if checkbox is checked/unchecked
- **How We Check**: Verify state ("checked"/"unchecked") is in content-desc
- **Type**: **Warning** if fails

### **8. WCAG 1.4.4 - Resize Text (Level AA)** 🆕
- **What**: Text should be resizable and meet minimum sizes
- **Why**: Users with low vision need larger text
- **How We Check**: 
  - Analyze element height as proxy for text size
  - Flag elements with height < 30px (likely small text)
  - Recommend minimum 14sp for normal text, 18sp for large text
- **Type**: **Warning** if fails
- **Limitation**: Heuristic-based (uses element height, not actual font size)

### **9. WCAG 1.4.3 - Contrast (Minimum) (Level AA)** 🆕
- **What**: Text must have sufficient color contrast
- **Why**: Low contrast makes text hard to read
- **How We Check**: 
  - **Currently**: Metadata-based warning for manual verification
  - **Recommendation**: Use contrast checker tool
  - **Required Ratios**: 
    - Normal text: 4.5:1
    - Large text (18pt+): 3:1
- **Type**: **Info/Warning** (manual verification needed)
- **Limitation**: Full automated checking requires pixel-level analysis

---

## 🎯 Check Summary

| Check | WCAG Level | Type | Automated | Impact |
|-------|------------|------|-----------|--------|
| Touch Target Size | AAA | Error | ✅ Full | High |
| Text Alternatives | A | Error | ✅ Full | Critical |
| Accessible Names | A | Error | ✅ Full | Critical |
| Focus Indicators | AA | Warning | ✅ Full | Medium |
| Semantic Structure | A | Warning | ✅ Full | Medium |
| Description Quality | Best Practice | Warning | ✅ Full | Low |
| State Information | A | Warning | ✅ Full | Medium |
| **Text Sizing** | **AA** | **Warning** | **⚠️ Heuristic** | **Medium** |
| **Color Contrast** | **AA** | **Info** | **⚠️ Partial** | **High** |

---

## 🔬 How Text Sizing Works

Since we can't directly access font sizes from the UI dump, we use a **heuristic approach**:

1. **Measure element height** from bounds
2. **Assume** text height correlates with font size
3. **Flag warnings** for elements < 30px height
4. **Recommend** checking actual font sizes in code

**Example:**
```
Element height: 24px → Warning (likely 10-12sp text)
Element height: 35px → Pass (likely 14-16sp text)
Element height: 48px → Pass (likely 18+sp text)
```

**To fix:**
```dart
// Before
Text('Hello', style: TextStyle(fontSize: 12))

// After
Text('Hello', style: TextStyle(fontSize: 14))  // Minimum
Text('Hello', style: TextStyle(fontSize: 18))  // Large text
```

---

## 🎨 How Color Contrast Works

Currently, we provide **manual verification guidance** because:

1. **UI Dump doesn't include color information**
2. **Full checking requires**:
   - Extract pixel colors from screenshot
   - Calculate luminance for foreground/background
   - Compute contrast ratio

**What we do:**
- Flag text elements for manual contrast verification
- Provide contrast ratio requirements
- Recommend using contrast checker tools

**Manual Verification Tools:**
- Chrome DevTools (Inspect → Accessibility)
- [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/)
- [Contrast Ratio Tool](https://contrast-ratio.com/)

**To fix in Flutter:**
```dart
// Bad: Low contrast
Text('Hello', style: TextStyle(color: Colors.grey))  // On white background

// Good: High contrast
Text('Hello', style: TextStyle(color: Colors.black))  // On white background
Text('Hello', style: TextStyle(color: Colors.white))  // On dark background
```

---

## 🚀 Future Enhancements

### **Full Color Contrast Automation** (Requires PIL/Pillow)

If you install Pillow, we can add:
```python
def check_color_contrast_full(self):
    """Full automated color contrast checking"""
    # 1. Load screenshot
    # 2. For each text element:
    #    - Extract foreground color (text)
    #    - Extract background color (behind text)
    #    - Calculate contrast ratio
    #    - Flag if < 4.5:1 (or 3:1 for large text)
```

**Install Pillow:**
```bash
pip3 install --user Pillow --break-system-packages
# or
brew install pillow
```

### **Actual Font Size Detection**

Would require:
- Access to app's compiled resources
- Or OCR to detect text size from screenshot
- Or instrumentation of the app

---

## 📊 Current Capabilities

✅ **Fully Automated** (7 checks):
- Touch target sizes
- Text alternatives
- Accessible names
- Focus indicators
- Semantic structure
- Description quality
- State information

⚠️ **Heuristic/Partial** (2 checks):
- Text sizing (uses element height)
- Color contrast (manual verification guidance)

---

## 💡 Best Practices

### **For Text Sizing:**
1. Always use `sp` units for text (not `dp` or `px`)
2. Minimum 14sp for body text
3. Minimum 18sp for large/heading text
4. Test with system font size increased
5. Support dynamic type/text scaling

### **For Color Contrast:**
1. Use high contrast color combinations
2. Test in both light and dark modes
3. Don't rely on color alone to convey information
4. Use contrast checker tools during design
5. Test with color blindness simulators

---

## 🎯 Scoring Impact

**Text Sizing:**
- Each warning: -1 point
- Typical impact: 5-10 points off score

**Color Contrast:**
- Info warnings don't affect score
- Manual verification required
- Critical for real-world accessibility

---

## 📚 Resources

- **WCAG 2.2 Guidelines**: https://www.w3.org/WAI/WCAG22/quickref/
- **Text Sizing**: https://www.w3.org/WAI/WCAG22/Understanding/resize-text
- **Color Contrast**: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum
- **Flutter Accessibility**: https://docs.flutter.dev/development/accessibility-and-localization/accessibility

---

**Updated:** December 12, 2025
**Total Checks:** 9 WCAG requirements
**Automation Level:** 7 fully automated, 2 heuristic/partial
