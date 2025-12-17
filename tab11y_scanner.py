#!/usr/bin/env python3
"""
Tab11y-style Keyboard Navigation Scanner for Android/Flutter Apps
Tests tab order, focus management, and keyboard accessibility
"""

import json
import subprocess

class TabOrderScanner:
    def __init__(self, ui_data_path):
        with open(ui_data_path, 'r') as f:
            self.ui_data = json.load(f)
        
        self.issues = []
        self.warnings = []
        self.passes = []
        self.tab_order = []
    
    def scan_all(self):
        """Run all keyboard accessibility scans"""
        print("⌨️  Running Tab Order & Keyboard Accessibility Scan...\n")
        
        self.analyze_focusable_elements()
        self.check_tab_order()
        self.check_focus_traps()
        self.check_keyboard_only_navigation()
        self.check_focus_indicators()
        self.check_skip_links()
        
        return self.generate_report()
    
    def analyze_focusable_elements(self):
        """Identify all focusable elements and their order"""
        print("🔍 Analyzing focusable elements...")
        
        focusable_elements = []
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['focusable'] or element['clickable']:
                # Calculate visual order (top-to-bottom, left-to-right)
                bounds = element['bounds']
                visual_order = (bounds['top'], bounds['left'])
                
                focusable_elements.append({
                    'index': i,
                    'element': element,
                    'visual_order': visual_order,
                    'focusable': element['focusable'],
                    'clickable': element['clickable']
                })
        
        # Sort by visual order
        focusable_elements.sort(key=lambda x: x['visual_order'])
        self.tab_order = focusable_elements
        
        print(f"   Found {len(focusable_elements)} focusable/clickable elements\n")
    
    def check_tab_order(self):
        """WCAG 2.4.3 - Focus Order (Level A)
        Check if tab order follows visual order"""
        print("📋 Checking tab order...")
        
        if len(self.tab_order) == 0:
            self.warnings.append({
                'severity': 'warning',
                'wcag': '2.4.3 Focus Order (Level A)',
                'issue': 'No focusable elements found',
                'recommendation': 'Ensure interactive elements are focusable for keyboard navigation',
                'element': 'Overall page'
            })
            return
        
        # Check for clickable but not focusable elements
        non_focusable_clickable = [
            item for item in self.tab_order 
            if item['clickable'] and not item['focusable']
        ]
        
        if non_focusable_clickable:
            for item in non_focusable_clickable:
                element = item['element']
                self.issues.append({
                    'severity': 'error',
                    'wcag': '2.4.3 Focus Order (Level A)',
                    'issue': 'Clickable element is not focusable',
                    'recommendation': 'Make this element focusable to support keyboard navigation',
                    'element': self.get_element_identifier(element),
                    'element_index': item['index']
                })
        
        # Check for logical tab order
        prev_y = -1
        for item in self.tab_order:
            if not item['focusable']:
                continue
                
            current_y = item['visual_order'][0]
            
            # If we jump backwards significantly, might be tab order issue
            if prev_y > 0 and current_y < prev_y - 100:
                element = item['element']
                self.warnings.append({
                    'severity': 'warning',
                    'wcag': '2.4.3 Focus Order (Level A)',
                    'issue': 'Potential tab order issue - element appears above previous focusable element',
                    'recommendation': 'Verify tab order follows reading order (top to bottom, left to right)',
                    'element': self.get_element_identifier(element),
                    'element_index': item['index']
                })
            
            prev_y = current_y
        
        if len(self.issues) == 0 and len([w for w in self.warnings if '2.4.3' in w['wcag']]) == 0:
            self.passes.append({
                'wcag': '2.4.3 Focus Order',
                'element': f'{len([i for i in self.tab_order if i["focusable"]])} focusable elements in logical order'
            })
    
    def check_focus_traps(self):
        """WCAG 2.1.2 - No Keyboard Trap (Level A)
        Check for potential focus traps"""
        print("🪤 Checking for focus traps...")
        
        # Look for modal dialogs or overlays
        overlays = [
            e for e in self.ui_data['elements']
            if 'Dialog' in e['class'] or 'Modal' in e['class'] or 'Overlay' in e['class']
        ]
        
        for i, element in enumerate(self.ui_data['elements']):
            if 'Dialog' in element['class'] or 'Modal' in element['class']:
                # Check if there's a close button
                close_buttons = [
                    e for e in self.ui_data['elements']
                    if e['desc'] and ('close' in e['desc'].lower() or 'dismiss' in e['desc'].lower())
                ]
                
                if not close_buttons:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '2.1.2 No Keyboard Trap (Level A)',
                        'issue': 'Modal/Dialog may create focus trap - no obvious close button found',
                        'recommendation': 'Ensure users can exit modals using keyboard (ESC key or focusable close button)',
                        'element': self.get_element_identifier(element),
                        'element_index': i
                    })
        
        if len([w for w in self.warnings if '2.1.2' in w['wcag']]) == 0:
            self.passes.append({
                'wcag': '2.1.2 No Keyboard Trap',
                'element': 'No obvious focus traps detected'
            })
    
    def check_keyboard_only_navigation(self):
        """WCAG 2.1.1 - Keyboard (Level A)
        Check if all functionality is available via keyboard"""
        print("⌨️  Checking keyboard-only navigation...")
        
        # Check for gesture-only controls
        gesture_indicators = ['swipe', 'pinch', 'drag', 'gesture']
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['desc']:
                desc_lower = element['desc'].lower()
                if any(indicator in desc_lower for indicator in gesture_indicators):
                    if not element['focusable']:
                        self.warnings.append({
                            'severity': 'warning',
                            'wcag': '2.1.1 Keyboard (Level A)',
                            'issue': f'Element with gesture hint ("{element["desc"]}") is not focusable',
                            'recommendation': 'Ensure gesture-based functionality has keyboard alternative',
                            'element': self.get_element_identifier(element),
                            'element_index': i
                        })
        
        # Check that all clickable elements are keyboard accessible
        clickable_not_focusable = [
            e for i, e in enumerate(self.ui_data['elements'])
            if e['clickable'] and not e['focusable']
        ]
        
        if len(clickable_not_focusable) > 0:
            self.issues.append({
                'severity': 'error',
                'wcag': '2.1.1 Keyboard (Level A)',
                'issue': f'{len(clickable_not_focusable)} clickable elements are not keyboard accessible',
                'recommendation': 'Make all interactive elements focusable',
                'element': 'Multiple elements'
            })
        else:
            self.passes.append({
                'wcag': '2.1.1 Keyboard',
                'element': 'All clickable elements are focusable'
            })
    
    def check_focus_indicators(self):
        """WCAG 2.4.7 - Focus Visible (Level AA)
        Check for focus indicators"""
        print("👁️  Checking focus indicators...")
        
        focusable_count = len([e for e in self.ui_data['elements'] if e['focusable']])
        
        if focusable_count > 0:
            # We can't directly check if focus indicators are visible from UI dump
            # But we can warn about the requirement
            self.warnings.append({
                'severity': 'info',
                'wcag': '2.4.7 Focus Visible (Level AA)',
                'issue': 'Focus indicators should be manually verified',
                'recommendation': f'Test keyboard navigation and ensure all {focusable_count} focusable elements show visible focus indicators',
                'element': 'Overall page'
            })
    
    def check_skip_links(self):
        """WCAG 2.4.1 - Bypass Blocks (Level A)
        Check for skip navigation links"""
        print("⏭️  Checking for skip links...")
        
        # Look for skip links or navigation shortcuts
        skip_indicators = ['skip', 'jump', 'bypass', 'shortcut']
        
        has_skip_link = False
        for element in self.ui_data['elements']:
            if element['desc']:
                desc_lower = element['desc'].lower()
                if any(indicator in desc_lower for indicator in skip_indicators):
                    has_skip_link = True
                    break
        
        # Only relevant if there are many focusable elements
        if len(self.tab_order) > 10 and not has_skip_link:
            self.warnings.append({
                'severity': 'info',
                'wcag': '2.4.1 Bypass Blocks (Level A)',
                'issue': 'No skip navigation links found',
                'recommendation': 'Consider adding skip links for pages with many focusable elements',
                'element': 'Overall page'
            })
        elif has_skip_link:
            self.passes.append({
                'wcag': '2.4.1 Bypass Blocks',
                'element': 'Skip navigation link found'
            })
    
    def get_element_identifier(self, element):
        """Get a human-readable identifier for an element"""
        if element['id']:
            return f"{element['class'].split('.')[-1]} (#{element['id']})"
        elif element['desc']:
            desc = element['desc'][:30] + '...' if len(element['desc']) > 30 else element['desc']
            return f"{element['class'].split('.')[-1]} (\"{desc}\")"
        elif element['text']:
            text = element['text'][:30] + '...' if len(element['text']) > 30 else element['text']
            return f"{element['class'].split('.')[-1]} (\"{text}\")"
        else:
            bounds = element['bounds']
            return f"{element['class'].split('.')[-1]} at [{bounds['left']},{bounds['top']}]"
    
    def generate_report(self):
        """Generate tab order report"""
        total_checks = len(self.issues) + len(self.warnings) + len(self.passes)
        
        # Calculate tab order visualization
        tab_order_viz = []
        for i, item in enumerate(self.tab_order, 1):
            if item['focusable']:
                element = item['element']
                tab_order_viz.append({
                    'order': i,
                    'element': self.get_element_identifier(element),
                    'position': f"({element['bounds']['left']}, {element['bounds']['top']})",
                    'focusable': item['focusable'],
                    'clickable': item['clickable']
                })
        
        report = {
            'summary': {
                'total_elements': len(self.ui_data['elements']),
                'focusable_elements': len([e for e in self.ui_data['elements'] if e['focusable']]),
                'clickable_elements': len([e for e in self.ui_data['elements'] if e['clickable']]),
                'total_checks': total_checks,
                'errors': len(self.issues),
                'warnings': len(self.warnings),
                'passes': len(self.passes),
                'score': self.calculate_score()
            },
            'tab_order': tab_order_viz,
            'issues': self.issues,
            'warnings': self.warnings,
            'passes': self.passes
        }
        
        return report
    
    def calculate_score(self):
        """Calculate keyboard accessibility score (0-100)"""
        total = len(self.issues) + len(self.warnings) + len(self.passes)
        if total == 0:
            return 100
        
        # Errors count as -3 points, warnings as -1 point
        deductions = (len(self.issues) * 3) + len(self.warnings)
        score = max(0, 100 - (deductions * 100 / total))
        return round(score, 1)
    
    def print_report(self, report):
        """Print formatted report to console"""
        print("\n" + "="*80)
        print("⌨️  TAB ORDER & KEYBOARD ACCESSIBILITY REPORT")
        print("="*80 + "\n")
        
        summary = report['summary']
        print(f"📱 Total Elements: {summary['total_elements']}")
        print(f"⌨️  Focusable Elements: {summary['focusable_elements']}")
        print(f"🖱️  Clickable Elements: {summary['clickable_elements']}")
        print(f"✅ Checks Performed: {summary['total_checks']}")
        print(f"❌ Errors: {summary['errors']}")
        print(f"⚠️  Warnings: {summary['warnings']}")
        print(f"✓  Passes: {summary['passes']}")
        print(f"\n🎯 Keyboard Accessibility Score: {summary['score']}/100")
        
        if summary['score'] >= 90:
            print("   Grade: A (Excellent) ⭐⭐⭐")
        elif summary['score'] >= 75:
            print("   Grade: B (Good) ⭐⭐")
        elif summary['score'] >= 60:
            print("   Grade: C (Fair) ⭐")
        else:
            print("   Grade: D (Needs Improvement) ⚠️")
        
        # Print tab order
        if report['tab_order']:
            print("\n" + "="*80)
            print("📋 TAB ORDER (Visual Order)")
            print("="*80 + "\n")
            for item in report['tab_order'][:20]:  # Show first 20
                status = "✓" if item['focusable'] else "✗"
                print(f"{item['order']:2d}. {status} {item['element']}")
                print(f"    Position: {item['position']}, Focusable: {item['focusable']}, Clickable: {item['clickable']}")
            
            if len(report['tab_order']) > 20:
                print(f"\n    ... and {len(report['tab_order']) - 20} more elements")
        
        if report['issues']:
            print("\n" + "="*80)
            print("❌ ERRORS (Must Fix)")
            print("="*80 + "\n")
            for i, issue in enumerate(report['issues'], 1):
                print(f"{i}. {issue['element']}")
                print(f"   WCAG: {issue['wcag']}")
                print(f"   Issue: {issue['issue']}")
                print(f"   Fix: {issue['recommendation']}")
                print()
        
        if report['warnings']:
            print("\n" + "="*80)
            print("⚠️  WARNINGS (Should Review)")
            print("="*80 + "\n")
            for i, warning in enumerate(report['warnings'], 1):
                print(f"{i}. {warning['element']}")
                print(f"   WCAG: {warning['wcag']}")
                print(f"   Issue: {warning['issue']}")
                print(f"   Recommendation: {warning['recommendation']}")
                print()
        
        print("\n" + "="*80)
        print("💡 KEYBOARD TESTING CHECKLIST")
        print("="*80 + "\n")
        print("Manual tests you should perform:")
        print("1. ⌨️  Navigate entire page using only Tab key")
        print("2. 👁️  Verify focus indicators are clearly visible")
        print("3. ↩️  Test all interactive elements with Enter/Space keys")
        print("4. ⬅️  Use Shift+Tab to navigate backwards")
        print("5. 🪤 Ensure you can escape from all modals/dialogs")
        print("6. 📱 Test with external keyboard on mobile device")
        print("7. 🔊 Test with screen reader (TalkBack) + keyboard")
        print("\n")

def main():
    scanner = TabOrderScanner('ui_data.json')
    
    report = scanner.scan_all()
    
    # Save report
    with open('tab_order_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print report
    scanner.print_report(report)
    
    print("📄 Full report saved to: tab_order_report.json")

if __name__ == '__main__':
    main()
