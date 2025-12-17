#!/usr/bin/env python3
"""
Enhanced WCAG Automated Accessibility Inspector for Flutter Apps
Now includes Color Contrast and Text Sizing checks
"""

import json
import re
import subprocess

class WCAGInspectorEnhanced:
    def __init__(self, ui_data_path, screenshot_path='screen.png'):
        with open(ui_data_path, 'r') as f:
            self.ui_data = json.load(f)
        
        self.screenshot_path = screenshot_path
        self.issues = []
        self.warnings = []
        self.passes = []
        
        # Minimum text sizes (in sp/dp for Android)
        self.MIN_TEXT_SIZE_NORMAL = 12  # WCAG recommends 14sp minimum
        self.MIN_TEXT_SIZE_LARGE = 18   # For large text
    
    def check_all(self):
        """Run all WCAG checks"""
        print("🔍 Running Enhanced WCAG Accessibility Checks...\n")

        self.check_touch_target_size()
        self.check_text_alternatives()
        self.check_interactive_elements()
        self.check_focus_indicators()
        self.check_semantic_structure()
        self.check_content_descriptions()
        self.check_state_information()
        self.check_text_sizing()
        self.check_color_contrast_metadata()
        self.check_input_labels()
        self.check_form_errors()
        self.check_headings()
        self.check_input_purpose()
        self.check_input_validation()
        self.check_keyboard_focus()
        self.check_language()

        return self.generate_report()
    
    def check_text_sizing(self):
        """WCAG 1.4.4 - Resize Text (Level AA)
        Text should be resizable and minimum sizes should be met"""
        print("📏 Checking text sizing...")
        
        # Get text elements from UI dump
        text_elements = self.get_text_elements_from_dump()
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['text'] and len(element['text'].strip()) > 0:
                # Check if text is too small based on bounds
                # Heuristic: if height is very small, text is likely too small
                height = element['bounds']['height']
                
                # Typical minimum touch-friendly text height is ~40px
                # For reading, minimum is ~30px
                if height < 30:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '1.4.4 Resize Text (Level AA)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Text element height ({height}px) may indicate small font size',
                        'recommendation': 'Ensure text is at least 14sp (normal) or 18sp (large text). Use sp units for text sizing.',
                        'element_index': i
                    })
                elif height >= 40:
                    self.passes.append({
                        'wcag': '1.4.4 Resize Text',
                        'element': self.get_element_identifier(element)
                    })
    
    def get_text_elements_from_dump(self):
        """Extract text elements with their properties"""
        text_elements = []
        for i, element in enumerate(self.ui_data['elements']):
            if element['text'] or 'Text' in element['class']:
                text_elements.append({
                    'index': i,
                    'text': element['text'],
                    'bounds': element['bounds'],
                    'class': element['class']
                })
        return text_elements
    
    def check_color_contrast_metadata(self):
        """WCAG 1.4.3 - Contrast (Minimum) (Level AA)
        Check for potential contrast issues using metadata"""
        print("🎨 Checking color contrast (metadata-based)...")
        
        # We can't fully check contrast without analyzing the screenshot
        # But we can provide warnings for elements that commonly have issues
        
        for i, element in enumerate(self.ui_data['elements']):
            # Check for text elements
            if element['text'] and len(element['text'].strip()) > 0:
                # Add a general recommendation
                self.warnings.append({
                    'severity': 'info',
                    'wcag': '1.4.3 Contrast (Minimum) (Level AA)',
                    'element': self.get_element_identifier(element),
                    'issue': 'Color contrast should be manually verified',
                    'recommendation': 'Ensure text has 4.5:1 contrast ratio (3:1 for large text). Use a contrast checker tool or enable "Show contrast" in DevTools.',
                    'element_index': i
                })
                break  # Only show this warning once
        
        # Note: For full contrast checking, we'd need to:
        # 1. Extract pixel colors from screenshot at text locations
        # 2. Calculate luminance for foreground and background
        # 3. Compute contrast ratio
        # This requires PIL/Pillow which we'll add as optional
    
    def check_touch_target_size(self):
        """WCAG 2.5.5 - Target Size (Level AAA)
        Touch targets should be at least 44x44 dp"""
        print("📏 Checking touch target sizes...")
        
        min_size = 44
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['clickable'] and element['bounds']:
                width = element['bounds']['width']
                height = element['bounds']['height']
                
                if width < min_size or height < min_size:
                    self.issues.append({
                        'severity': 'error',
                        'wcag': '2.5.5 Target Size (Level AAA)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Touch target too small: {width}×{height}px (minimum 44×44px)',
                        'recommendation': 'Increase the size or padding of this interactive element',
                        'element_index': i
                    })
                else:
                    self.passes.append({
                        'wcag': '2.5.5 Target Size',
                        'element': self.get_element_identifier(element)
                    })
    
    def check_text_alternatives(self):
        """WCAG 1.1.1 - Non-text Content (Level A)"""
        print("📝 Checking text alternatives...")
        
        for i, element in enumerate(self.ui_data['elements']):
            if 'ImageView' in element['class'] or 'Icon' in element['class']:
                has_desc = bool(element['desc'])
                has_text = bool(element['text'])
                
                if not has_desc and not has_text:
                    self.issues.append({
                        'severity': 'error',
                        'wcag': '1.1.1 Non-text Content (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': 'Image/Icon missing content description',
                        'recommendation': 'Add a content-desc attribute describing the image purpose',
                        'element_index': i
                    })
    
    def check_interactive_elements(self):
        """WCAG 4.1.2 - Name, Role, Value (Level A)"""
        print("🎯 Checking interactive elements...")
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['clickable'] or element['focusable']:
                has_desc = bool(element['desc'])
                has_text = bool(element['text'])
                
                if not has_desc and not has_text:
                    self.issues.append({
                        'severity': 'error',
                        'wcag': '4.1.2 Name, Role, Value (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': 'Interactive element missing accessible name',
                        'recommendation': 'Add content-desc or text to describe the element\'s purpose',
                        'element_index': i
                    })
    
    def check_focus_indicators(self):
        """WCAG 2.4.7 - Focus Visible (Level AA)"""
        print("👁️ Checking focus indicators...")
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['clickable'] and not element['focusable']:
                self.warnings.append({
                    'severity': 'warning',
                    'wcag': '2.4.7 Focus Visible (Level AA)',
                    'element': self.get_element_identifier(element),
                    'issue': 'Clickable element is not focusable',
                    'recommendation': 'Ensure this element can receive keyboard focus',
                    'element_index': i
                })
    
    def check_semantic_structure(self):
        """WCAG 1.3.1 - Info and Relationships (Level A)"""
        print("🏗️ Checking semantic structure...")
        
        buttons = [e for e in self.ui_data['elements'] if 'Button' in e['class']]
        if len(buttons) == 0:
            self.warnings.append({
                'severity': 'warning',
                'wcag': '1.3.1 Info and Relationships (Level A)',
                'element': 'Overall structure',
                'issue': 'No Button elements found - all interactive elements are generic Views',
                'recommendation': 'Use semantic widgets (Button, etc.) instead of generic Views with click handlers',
                'element_index': None
            })
    
    def check_content_descriptions(self):
        """Check quality of content descriptions"""
        print("💬 Checking content description quality...")
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['desc']:
                desc = element['desc']
                
                # Check for generic descriptions
                generic_terms = ['button', 'image', 'icon', 'view', 'click here', 'tap here']
                if any(term in desc.lower() for term in generic_terms) and len(desc.split()) <= 2:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '1.1.1 Non-text Content (Best Practice)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Generic or unclear content description: "{desc}"',
                        'recommendation': 'Provide a more descriptive label that explains the element\'s purpose',
                        'element_index': i
                    })
                
                # Check for very long descriptions
                if len(desc) > 100:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '1.1.1 Non-text Content (Best Practice)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Content description too long ({len(desc)} characters)',
                        'recommendation': 'Keep descriptions concise (under 100 characters)',
                        'element_index': i
                    })
    
    def check_state_information(self):
        """WCAG 4.1.2 - Name, Role, Value (Level A)"""
        print("ℹ️ Checking state information...")
        
        for i, element in enumerate(self.ui_data['elements']):
            if element['checkable']:
                state = 'checked' if element['checked'] else 'unchecked'
                if element['desc'] and state.lower() not in element['desc'].lower():
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '4.1.2 Name, Role, Value (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Checkable element state ({state}) not in content description',
                        'recommendation': f'Include state information in content-desc (e.g., "Checkbox, {state}")',
                        'element_index': i
                    })

    def check_input_labels(self):
        """WCAG 3.3.2 - Labels or Instructions (Level A)
        Form inputs must have associated labels"""
        print("🏷️ Checking input field labels...")

        input_patterns = ['EditText', 'TextField', 'TextFormField', 'TextInput',
                         'AutoCompleteTextView', 'SearchView', 'NumberPicker']

        for i, element in enumerate(self.ui_data['elements']):
            is_input = any(pattern in element['class'] for pattern in input_patterns)

            if is_input:
                has_desc = bool(element['desc'] and element['desc'].strip())
                has_text = bool(element['text'] and element['text'].strip())

                if not has_desc and not has_text:
                    self.issues.append({
                        'severity': 'error',
                        'wcag': '3.3.2 Labels or Instructions (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': 'Input field missing accessible label',
                        'recommendation': 'Add content-desc, hint text, or labelFor association',
                        'element_index': i
                    })
                else:
                    self.passes.append({
                        'wcag': '3.3.2 Labels or Instructions',
                        'element': self.get_element_identifier(element)
                    })

    def check_form_errors(self):
        """WCAG 3.3.1 - Error Identification (Level A)
        Check for proper error identification in forms"""
        print("⚠️ Checking form error identification...")

        error_patterns = ['error', 'invalid', 'required', 'warning']
        input_patterns = ['EditText', 'TextField', 'TextFormField', 'TextInput']

        for i, element in enumerate(self.ui_data['elements']):
            # Check if element appears to be an error message
            is_error_element = False
            if element['id']:
                is_error_element = any(p in element['id'].lower() for p in error_patterns)
            if element['desc']:
                is_error_element = is_error_element or any(p in element['desc'].lower() for p in error_patterns)

            # Check inputs in error state
            is_input = any(p in element['class'] for p in input_patterns)
            if is_input and element['id'] and any(p in element['id'].lower() for p in error_patterns):
                if not (element['desc'] and any(p in element['desc'].lower() for p in error_patterns)):
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '3.3.1 Error Identification (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': 'Input may be in error state but not announced to screen readers',
                        'recommendation': 'Include error description in content-desc when field is invalid',
                        'element_index': i
                    })

    def check_headings(self):
        """WCAG 1.3.1 - Info and Relationships (Level A)
        Check that headings are properly identified"""
        print("📑 Checking heading structure...")

        heading_patterns = ['title', 'header', 'heading', 'headline', 'section_title']
        potential_headings = []

        for i, element in enumerate(self.ui_data['elements']):
            is_potential_heading = False
            reason = ''

            # Check by resource ID
            if element['id']:
                id_lower = element['id'].lower()
                if any(p in id_lower for p in heading_patterns):
                    is_potential_heading = True
                    reason = f'ID contains heading keyword'

            # Check by class name
            class_lower = element['class'].lower()
            if 'textview' in class_lower or 'text' in class_lower:
                # Large text elements might be headings
                if element['bounds'] and element['bounds']['height'] > 60:
                    is_potential_heading = True
                    reason = 'Large text element'

            if is_potential_heading:
                potential_headings.append((i, element, reason))

        # Analyze heading structure
        if potential_headings:
            for i, element, reason in potential_headings:
                has_accessible_name = bool(element['desc'] or element['text'])

                if not has_accessible_name:
                    self.issues.append({
                        'severity': 'error',
                        'wcag': '1.3.1 Info and Relationships (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Potential heading ({reason}) missing accessible name',
                        'recommendation': 'Add content-desc or text to heading elements',
                        'element_index': i
                    })
                else:
                    # Note: Android uiautomator doesn't expose isHeading attribute
                    # This is a limitation - we can only detect potential headings
                    self.warnings.append({
                        'severity': 'info',
                        'wcag': '1.3.1 Info and Relationships (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Verify heading semantics ({reason})',
                        'recommendation': 'Ensure Semantics(header: true) in Flutter or accessibilityHeading="true" in Android',
                        'element_index': i
                    })

            self.passes.append({
                'wcag': '1.3.1 Headings',
                'element': f'{len(potential_headings)} potential heading(s) found'
            })
        else:
            self.warnings.append({
                'severity': 'warning',
                'wcag': '1.3.1 Info and Relationships (Level A)',
                'element': 'Page structure',
                'issue': 'No heading elements detected',
                'recommendation': 'Add heading elements to structure content (use title IDs or Semantics(header: true))',
                'element_index': None
            })

    def check_input_purpose(self):
        """WCAG 1.3.5 - Identify Input Purpose (Level AA)
        Input fields should communicate the type of content expected"""
        print("🎯 Checking input purpose identification...")

        input_patterns = ['EditText', 'TextField', 'TextFormField', 'TextInput', 'AutoCompleteTextView']

        # Known input types and their expected identifiers
        input_types = {
            'email': ['email', 'e-mail', 'correo'],
            'phone': ['phone', 'tel', 'mobile', 'cell', 'telefono'],
            'password': ['password', 'pwd', 'pass', 'contraseña'],
            'name': ['name', 'nombre', 'first_name', 'last_name', 'full_name'],
            'address': ['address', 'street', 'city', 'zip', 'postal', 'direccion'],
            'date': ['date', 'birth', 'dob', 'fecha'],
            'credit_card': ['card', 'credit', 'cc_number', 'cvv', 'tarjeta'],
            'username': ['username', 'user', 'login', 'usuario'],
            'search': ['search', 'query', 'buscar', 'busqueda']
        }

        for i, element in enumerate(self.ui_data['elements']):
            is_input = any(pattern in element['class'] for pattern in input_patterns)

            if is_input:
                element_id = (element['id'] or '').lower()
                element_desc = (element['desc'] or '').lower()
                element_text = (element['text'] or '').lower()
                combined = f"{element_id} {element_desc} {element_text}"

                # Detect input type from ID
                detected_type = None
                for input_type, keywords in input_types.items():
                    if any(kw in element_id for kw in keywords):
                        detected_type = input_type
                        break

                if detected_type:
                    # Check if the purpose is communicated accessibly
                    type_communicated = any(
                        any(kw in element_desc or kw in element_text for kw in keywords)
                        for input_type, keywords in input_types.items()
                        if input_type == detected_type
                    )

                    if not type_communicated:
                        self.warnings.append({
                            'severity': 'warning',
                            'wcag': '1.3.5 Identify Input Purpose (Level AA)',
                            'element': self.get_element_identifier(element),
                            'issue': f'Input appears to be for {detected_type} but purpose not in accessible description',
                            'recommendation': f'Add input type hint in content-desc (e.g., "Email address", "Phone number") or use autofillHints',
                            'element_index': i
                        })
                    else:
                        self.passes.append({
                            'wcag': '1.3.5 Identify Input Purpose',
                            'element': self.get_element_identifier(element)
                        })
                else:
                    # Generic input without detectable type
                    has_any_hint = bool(element_desc or element_text)
                    if not has_any_hint:
                        self.warnings.append({
                            'severity': 'warning',
                            'wcag': '1.3.5 Identify Input Purpose (Level AA)',
                            'element': self.get_element_identifier(element),
                            'issue': 'Input field has no hint about expected content type',
                            'recommendation': 'Add content-desc or hint text describing what to enter (e.g., "Enter your email")',
                            'element_index': i
                        })

    def check_input_validation(self):
        """WCAG 3.3.1/3.3.3 - Error Identification & Error Suggestion
        Check if input content appears invalid for its type"""
        print("✅ Checking input content validation...")

        input_patterns = ['EditText', 'TextField', 'TextFormField', 'TextInput']

        # Validation rules for different input types
        validations = {
            'email': {
                'keywords': ['email', 'e-mail', 'correo'],
                'check': lambda text: '@' in text and '.' in text.split('@')[-1] if text else True,
                'error': 'Email appears invalid (missing @)',
                'suggestion': 'Email should contain @ and domain (e.g., user@example.com)'
            },
            'phone': {
                'keywords': ['phone', 'tel', 'mobile', 'telefono'],
                'check': lambda text: any(c.isdigit() for c in text) and len(re.sub(r'\D', '', text)) >= 7 if text else True,
                'error': 'Phone number appears invalid',
                'suggestion': 'Phone should contain at least 7 digits'
            },
            'url': {
                'keywords': ['url', 'website', 'link', 'http'],
                'check': lambda text: text.startswith(('http://', 'https://')) or '.' in text if text else True,
                'error': 'URL appears invalid',
                'suggestion': 'URL should start with http:// or https://'
            },
            'date': {
                'keywords': ['date', 'fecha', 'birth', 'dob'],
                'check': lambda text: any(c.isdigit() for c in text) if text else True,
                'error': 'Date appears invalid',
                'suggestion': 'Date should contain numbers in expected format'
            },
            'zip': {
                'keywords': ['zip', 'postal', 'postcode'],
                'check': lambda text: len(re.sub(r'\D', '', text)) >= 4 if text else True,
                'error': 'Postal code appears invalid',
                'suggestion': 'Postal code should contain at least 4 digits'
            }
        }

        for i, element in enumerate(self.ui_data['elements']):
            is_input = any(pattern in element['class'] for pattern in input_patterns)

            if is_input and element['text']:  # Only check if there's content
                element_id = (element['id'] or '').lower()
                element_desc = (element['desc'] or '').lower()
                text_content = element['text'].strip()

                if not text_content:
                    continue

                # Detect input type and validate
                for input_type, rules in validations.items():
                    if any(kw in element_id or kw in element_desc for kw in rules['keywords']):
                        if not rules['check'](text_content):
                            self.issues.append({
                                'severity': 'error',
                                'wcag': '3.3.1 Error Identification (Level A)',
                                'element': self.get_element_identifier(element),
                                'issue': f"{rules['error']}: '{text_content}'",
                                'recommendation': rules['suggestion'],
                                'element_index': i
                            })

                            # Also check if error is announced (3.3.3)
                            if not any(err in element_desc for err in ['error', 'invalid', 'incorrect']):
                                self.warnings.append({
                                    'severity': 'warning',
                                    'wcag': '3.3.3 Error Suggestion (Level AA)',
                                    'element': self.get_element_identifier(element),
                                    'issue': 'Invalid input detected but no error message in accessible description',
                                    'recommendation': 'Update content-desc to include error message when input is invalid',
                                    'element_index': i
                                })
                        break

    def check_keyboard_focus(self):
        """WCAG 2.1.1 - Keyboard (Level A)
        Check for elements that may not be keyboard accessible"""
        print("⌨️ Checking keyboard accessibility...")

        # Classes that have built-in keyboard focus in Android/Flutter
        keyboard_focusable_classes = [
            'Button', 'EditText', 'CheckBox', 'RadioButton', 'Switch',
            'ToggleButton', 'Spinner', 'SeekBar', 'RatingBar',
            'CompoundButton', 'TextView',  # TextView only if clickable
        ]

        # Classes that are often custom widgets without keyboard support
        suspect_classes = ['View', 'FrameLayout', 'LinearLayout', 'RelativeLayout',
                          'ConstraintLayout', 'ImageView', 'Image']

        for i, element in enumerate(self.ui_data['elements']):
            if element['clickable']:
                class_name = element['class'].split('.')[-1]

                # Check if it's a suspect class (likely custom widget)
                is_suspect = any(suspect in class_name for suspect in suspect_classes)
                is_known_focusable = any(kf in class_name for kf in keyboard_focusable_classes)

                if is_suspect and not is_known_focusable:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '2.1.1 Keyboard (Level A)',
                        'element': self.get_element_identifier(element),
                        'issue': f'Clickable {class_name} may not be keyboard accessible',
                        'recommendation': 'Use Focus widget in Flutter, or wrap in InkWell/ElevatedButton. Verify with physical keyboard.',
                        'element_index': i
                    })
                elif element['focusable'] and is_known_focusable:
                    self.passes.append({
                        'wcag': '2.1.1 Keyboard',
                        'element': self.get_element_identifier(element)
                    })

    def check_language(self):
        """WCAG 3.1.1 - Language of Page (Level A)
        WCAG 3.1.2 - Language of Parts (Level AA)
        Check language identification"""
        print("🌐 Checking language settings...")

        # Get device locale
        device_locale = None
        try:
            result = subprocess.run(
                ['adb', 'shell', 'getprop', 'persist.sys.locale'],
                capture_output=True, text=True, timeout=5
            )
            device_locale = result.stdout.strip()
            if not device_locale:
                result = subprocess.run(
                    ['adb', 'shell', 'getprop', 'ro.product.locale'],
                    capture_output=True, text=True, timeout=5
                )
                device_locale = result.stdout.strip()
        except:
            device_locale = 'unknown'

        # Common language patterns (basic detection) - includes common UI words
        language_patterns = {
            'es': ['descubre', 'viajes', 'ayuda', 'ajustes', 'buscar', 'vuelos', 'hoteles', 'precio',
                   'reservar', 'habitación', 'salir', 'entrar', 'inicio', 'viajar', 'listos', 'vamos',
                   'mis', 'cuenta', 'perfil', 'configuración', 'cerrar', 'aceptar', 'cancelar'],
            'de': ['entdecken', 'reisen', 'hilfe', 'einstellungen', 'suche', 'flüge', 'hotels', 'preis',
                   'buchen', 'zimmer', 'ausgang', 'eingang', 'konto', 'profil', 'schließen', 'abbrechen'],
            'fr': ['découvrir', 'voyages', 'aide', 'paramètres', 'recherche', 'vols', 'hôtels', 'prix',
                   'réserver', 'chambre', 'sortie', 'entrée', 'compte', 'profil', 'fermer', 'annuler'],
            'it': ['scopri', 'viaggi', 'aiuto', 'impostazioni', 'ricerca', 'voli', 'alberghi', 'prezzo',
                   'prenotare', 'camera', 'uscita', 'entrata', 'account', 'profilo', 'chiudi', 'annulla'],
            'pt': ['descobrir', 'viagens', 'ajuda', 'configurações', 'pesquisa', 'voos', 'hotéis', 'preço',
                   'reservar', 'quarto', 'saída', 'entrada', 'conta', 'perfil', 'fechar', 'cancelar'],
            'en': ['discover', 'trips', 'help', 'settings', 'search', 'flights', 'hotels', 'price',
                   'book', 'room', 'exit', 'enter', 'account', 'profile', 'close', 'cancel', 'ready'],
        }

        # Collect all text content
        all_text = []
        for element in self.ui_data['elements']:
            if element['text']:
                all_text.append(element['text'].lower())
            if element['desc']:
                all_text.append(element['desc'].lower())

        combined_text = ' '.join(all_text)

        # Detect languages present
        detected_languages = []
        for lang, patterns in language_patterns.items():
            matches = sum(1 for p in patterns if p in combined_text)
            if matches >= 2:  # At least 2 matches to count
                detected_languages.append((lang, matches))

        detected_languages.sort(key=lambda x: x[1], reverse=True)

        # Report findings
        if device_locale:
            primary_lang = device_locale.split('-')[0].lower() if device_locale else 'unknown'

            self.passes.append({
                'wcag': '3.1.1 Language of Page',
                'element': f'Device locale: {device_locale}'
            })

            # Check for language mismatches
            if detected_languages:
                main_detected = detected_languages[0][0]

                if len(detected_languages) > 1:
                    langs = ', '.join([f"{l[0]} ({l[1]} matches)" for l in detected_languages])
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '3.1.2 Language of Parts (Level AA)',
                        'element': 'Page content',
                        'issue': f'Multiple languages detected: {langs}',
                        'recommendation': 'Use Semantics with locale/textDirection for content in different languages',
                        'element_index': None
                    })

                if primary_lang != 'unknown' and main_detected != primary_lang:
                    self.warnings.append({
                        'severity': 'warning',
                        'wcag': '3.1.1 Language of Page (Level A)',
                        'element': 'Page content',
                        'issue': f'Content appears to be in {main_detected} but device is set to {device_locale}',
                        'recommendation': 'Ensure app language matches content, or set Localizations.override',
                        'element_index': None
                    })
        else:
            self.warnings.append({
                'severity': 'info',
                'wcag': '3.1.1 Language of Page (Level A)',
                'element': 'App configuration',
                'issue': 'Could not determine device locale',
                'recommendation': 'Ensure app sets language via MaterialApp locale parameter',
                'element_index': None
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
        """Generate accessibility report"""
        total_checks = len(self.issues) + len(self.warnings) + len(self.passes)
        
        report = {
            'summary': {
                'total_elements': len(self.ui_data['elements']),
                'total_checks': total_checks,
                'errors': len(self.issues),
                'warnings': len(self.warnings),
                'passes': len(self.passes),
                'score': self.calculate_score()
            },
            'issues': self.issues,
            'warnings': self.warnings,
            'passes': self.passes
        }
        
        return report
    
    def calculate_score(self):
        """Calculate accessibility score (0-100)"""
        total = len(self.issues) + len(self.warnings) + len(self.passes)
        if total == 0:
            return 100
        
        # Errors count as -2 points, warnings as -1 point
        deductions = (len(self.issues) * 2) + len(self.warnings)
        score = max(0, 100 - (deductions * 100 / total))
        return round(score, 1)
    
    def print_report(self, report):
        """Print formatted report to console"""
        print("\n" + "="*80)
        print("📊 ENHANCED WCAG ACCESSIBILITY REPORT")
        print("="*80 + "\n")
        
        summary = report['summary']
        print(f"📱 Total Elements Analyzed: {summary['total_elements']}")
        print(f"✅ Checks Performed: {summary['total_checks']}")
        print(f"❌ Errors: {summary['errors']}")
        print(f"⚠️  Warnings: {summary['warnings']}")
        print(f"✓  Passes: {summary['passes']}")
        print(f"\n🎯 Accessibility Score: {summary['score']}/100")
        
        if summary['score'] >= 90:
            print("   Grade: A (Excellent) ⭐⭐⭐")
        elif summary['score'] >= 75:
            print("   Grade: B (Good) ⭐⭐")
        elif summary['score'] >= 60:
            print("   Grade: C (Fair) ⭐")
        else:
            print("   Grade: D (Needs Improvement) ⚠️")
        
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
            print("⚠️  WARNINGS (Should Fix)")
            print("="*80 + "\n")
            for i, warning in enumerate(report['warnings'], 1):
                print(f"{i}. {warning['element']}")
                print(f"   WCAG: {warning['wcag']}")
                print(f"   Issue: {warning['issue']}")
                print(f"   Recommendation: {warning['recommendation']}")
                print()
        
        print("\n" + "="*80)
        print("💡 RECOMMENDATIONS")
        print("="*80 + "\n")
        print("1. Fix all errors to meet WCAG Level A compliance")
        print("2. Address warnings to improve overall accessibility")
        print("3. Test with screen readers (TalkBack on Android)")
        print("4. Manually verify color contrast using a contrast checker")
        print("5. Test text resizing (increase font size in settings)")
        print("6. Test keyboard navigation and focus management")
        print("\n")

def main():
    inspector = WCAGInspectorEnhanced('ui_data.json')
    
    report = inspector.check_all()
    
    # Save report
    with open('accessibility_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print report
    inspector.print_report(report)
    
    print("📄 Full report saved to: accessibility_report.json")

if __name__ == '__main__':
    main()
