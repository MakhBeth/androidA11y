#!/bin/bash

echo "🔍 Running Complete Accessibility Scan..."
echo "=========================================="
echo ""

# Run WCAG accessibility check
echo "1️⃣  WCAG Compliance Check"
echo "-------------------------------------------"
python3 wcag_inspector.py
echo ""

# Run Tab Order check
echo "2️⃣  Keyboard Navigation & Tab Order Check"
echo "-------------------------------------------"
python3 tab11y_scanner.py
echo ""

echo "=========================================="
echo "✅ Complete Accessibility Scan Finished!"
echo "=========================================="
echo ""
echo "📊 Reports generated:"
echo "   - accessibility_report.json (WCAG compliance)"
echo "   - tab_order_report.json (Keyboard navigation)"
echo ""
echo "🌐 View in inspector: http://localhost:8080/ui_inspector_v2.html"
echo ""
