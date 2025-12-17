let uiData = null;
let a11yReport = null;
let selectedElement = null;
let showOverlays = true;
let currentTab = 'tree';

// Load UI data
async function loadUIData() {
    try {
        const response = await fetch('ui_data.json');
        uiData = await response.json();
        renderTree();
        renderOverlays();
        updateStats();
    } catch (error) {
        console.error('Error loading UI data:', error);
    }
}

// Load accessibility report
async function loadA11yReport() {
    try {
        const response = await fetch('accessibility_report.json');
        a11yReport = await response.json();
        renderA11ySummary();
        renderIssueList();
        updateA11yIndicators();
        updateStats();
    } catch (error) {
        console.error('Error loading accessibility report:', error);
        a11yReport = null;
    }
}

// Track expanded state
let expandedNodes = new Set();

// Render tree view
function renderTree() {
    const container = document.getElementById('treeContainer');
    container.innerHTML = '';

    if (!uiData || !uiData.elements) return;

    // Find root elements (those with no parent)
    const rootIndices = uiData.elements
        .map((el, i) => ({ el, i }))
        .filter(({ el }) => el.parentIndex === null)
        .map(({ i }) => i);

    rootIndices.forEach(index => {
        const node = createTreeNode(uiData.elements[index], index);
        container.appendChild(node);
    });
}

// Create tree node with children
function createTreeNode(element, index) {
    const wrapper = document.createElement('div');
    wrapper.className = 'tree-node-wrapper';

    const div = document.createElement('div');
    div.className = 'tree-node';
    div.dataset.index = index;
    div.style.paddingLeft = `${(element.depth || 0) * 16 + 8}px`;

    const hasChildren = element.childIndices && element.childIndices.length > 0;
    const isExpanded = expandedNodes.has(index);

    // Toggle arrow for expandable nodes
    const toggleIcon = hasChildren
        ? `<span class="node-toggle ${isExpanded ? 'expanded' : ''}">${isExpanded ? '▼' : '▶'}</span>`
        : '<span class="node-toggle-placeholder"></span>';

    const icon = element.clickable ? '🔘' : (element.focusable ? '🎯' : '📦');
    const label = element.class.split('.').pop();
    const id = element.id ? `#${element.id.split('/').pop()}` : '';
    const desc = element.desc ? `"${element.desc.substring(0, 20)}${element.desc.length > 20 ? '...' : ''}"` : '';
    const text = element.text ? `"${element.text.substring(0, 20)}${element.text.length > 20 ? '...' : ''}"` : '';

    // Check for accessibility issues
    let badge = '';
    if (a11yReport) {
        const hasError = a11yReport.issues.some(issue => issue.element_index === index);
        const hasWarning = a11yReport.warnings.some(warning => warning.element_index === index);

        if (hasError) {
            div.classList.add('has-issue');
            badge = '<span class="node-badge error">!</span>';
        } else if (hasWarning) {
            div.classList.add('has-warning');
            badge = '<span class="node-badge warning">⚠</span>';
        }
    }

    div.innerHTML = `
        ${toggleIcon}
        <span class="node-icon">${icon}</span>
        <span class="node-label">${label}</span>
        ${id ? `<span class="node-id">${id}</span>` : ''}
        ${text ? `<span class="node-text">${text}</span>` : ''}
        ${desc ? `<span class="node-desc">${desc}</span>` : ''}
        ${badge}
    `;

    // Click on toggle to expand/collapse
    div.addEventListener('click', (e) => {
        e.stopPropagation();

        // If clicking on toggle icon
        if (e.target.classList.contains('node-toggle') && hasChildren) {
            if (expandedNodes.has(index)) {
                expandedNodes.delete(index);
            } else {
                expandedNodes.add(index);
            }
            renderTree();
            // Restore selection
            if (selectedElement !== null) {
                const selectedNode = document.querySelector(`.tree-node[data-index="${selectedElement}"]`);
                if (selectedNode) selectedNode.classList.add('selected');
            }
        } else {
            selectElement(index);
        }
    });

    wrapper.appendChild(div);

    // Render children if expanded
    if (hasChildren && isExpanded) {
        const childrenContainer = document.createElement('div');
        childrenContainer.className = 'tree-children';

        element.childIndices.forEach(childIndex => {
            const childNode = createTreeNode(uiData.elements[childIndex], childIndex);
            childrenContainer.appendChild(childNode);
        });

        wrapper.appendChild(childrenContainer);
    }

    return wrapper;
}

// Expand all nodes
function expandAllNodes() {
    if (!uiData) return;
    uiData.elements.forEach((el, i) => {
        if (el.childIndices && el.childIndices.length > 0) {
            expandedNodes.add(i);
        }
    });
    renderTree();
}

// Collapse all nodes
function collapseAllNodes() {
    expandedNodes.clear();
    renderTree();
}

// Render overlays
function renderOverlays() {
    const overlay = document.getElementById('overlay');
    overlay.innerHTML = '';
    
    if (!uiData || !showOverlays) return;

    const img = document.getElementById('screenshot');
    const imgWidth = img.naturalWidth;
    const imgHeight = img.naturalHeight;

    uiData.elements.forEach((element, index) => {
        if (!element.bounds || element.bounds.width === 0 || element.bounds.height === 0) return;

        const box = document.createElement('div');
        box.className = 'highlight-box';
        box.dataset.index = index;
        
        // Check for accessibility issues
        if (a11yReport) {
            const hasError = a11yReport.issues.some(issue => issue.element_index === index);
            const hasWarning = a11yReport.warnings.some(warning => warning.element_index === index);
            
            if (hasError) {
                box.classList.add('has-error');
            } else if (hasWarning) {
                box.classList.add('has-warning');
            }
        }
        
        const left = (element.bounds.left / imgWidth) * 100;
        const top = (element.bounds.top / imgHeight) * 100;
        const width = (element.bounds.width / imgWidth) * 100;
        const height = (element.bounds.height / imgHeight) * 100;
        
        box.style.left = `${left}%`;
        box.style.top = `${top}%`;
        box.style.width = `${width}%`;
        box.style.height = `${height}%`;
        
        box.addEventListener('click', (e) => {
            e.stopPropagation();
            selectElement(index);
        });
        
        overlay.appendChild(box);
    });
}

// Select element
function selectElement(index) {
    selectedElement = index;

    // Expand all parent nodes to make selected node visible
    expandParentsOf(index);

    // Re-render tree to show expanded parents
    renderTree();

    // Update tree selection
    document.querySelectorAll('.tree-node').forEach(node => {
        node.classList.toggle('selected', parseInt(node.dataset.index) === index);
    });

    // Update overlays
    document.querySelectorAll('.highlight-box').forEach(box => {
        box.classList.toggle('selected', parseInt(box.dataset.index) === index);
    });

    // Update focus order badges
    document.querySelectorAll('.focus-order-badge').forEach(badge => {
        badge.classList.toggle('selected', parseInt(badge.dataset.elementIndex) === index);
    });

    // Update properties panel
    showProperties(uiData.elements[index], index);

    // Scroll to element in tree
    setTimeout(() => {
        const selectedNode = document.querySelector(`.tree-node[data-index="${index}"]`);
        if (selectedNode) {
            selectedNode.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    }, 50);
}

// Expand all parent nodes of an element
function expandParentsOf(index) {
    if (!uiData || !uiData.elements[index]) return;

    let element = uiData.elements[index];
    let parentIndex = element.parentIndex;

    while (parentIndex !== null && parentIndex !== undefined) {
        expandedNodes.add(parentIndex);
        element = uiData.elements[parentIndex];
        parentIndex = element.parentIndex;
    }
}

// Show properties
function showProperties(element, index) {
    const panel = document.getElementById('propertiesPanel');
    
    // Get accessibility issues for this element
    let a11yIssuesHTML = '';
    if (a11yReport) {
        const issues = a11yReport.issues.filter(issue => issue.element_index === index);
        const warnings = a11yReport.warnings.filter(warning => warning.element_index === index);
        
        if (issues.length > 0 || warnings.length > 0) {
            a11yIssuesHTML = '<div class="a11y-issues-in-props"><h4>♿ Accessibility Issues</h4>';
            
            issues.forEach(issue => {
                a11yIssuesHTML += `
                    <div class="a11y-issue-item">
                        <strong>❌ ${issue.wcag}</strong><br>
                        ${issue.issue}<br>
                        <em>Fix: ${issue.recommendation}</em>
                    </div>
                `;
            });
            
            warnings.forEach(warning => {
                a11yIssuesHTML += `
                    <div class="a11y-issue-item">
                        <strong>⚠️ ${warning.wcag}</strong><br>
                        ${warning.issue}<br>
                        <em>Recommendation: ${warning.recommendation}</em>
                    </div>
                `;
            });
            
            a11yIssuesHTML += '</div>';
        }
    }
    
    panel.innerHTML = `
        <h3>${element.class.split('.').pop()}</h3>
        
        ${a11yIssuesHTML}
        
        <div class="property-group">
            <h4>Identification</h4>
            ${element.id ? `<div class="property"><span class="property-key">Resource ID</span><span class="property-value">${element.id}</span></div>` : ''}
            <div class="property"><span class="property-key">Class</span><span class="property-value">${element.class}</span></div>
            <div class="property"><span class="property-key">Package</span><span class="property-value">${element.package}</span></div>
            ${element.desc ? `<div class="property"><span class="property-key">Description</span><span class="property-value">${element.desc}</span></div>` : ''}
            ${element.text ? `<div class="property"><span class="property-key">Text</span><span class="property-value">${element.text}</span></div>` : ''}
        </div>
        
        <div class="property-group">
            <h4>Layout</h4>
            <div class="property"><span class="property-key">Position</span><span class="property-value">(${element.bounds.left}, ${element.bounds.top})</span></div>
            <div class="property"><span class="property-key">Size</span><span class="property-value">${element.bounds.width} × ${element.bounds.height}</span></div>
            <div class="property"><span class="property-key">Bounds</span><span class="property-value">[${element.bounds.left},${element.bounds.top}][${element.bounds.right},${element.bounds.bottom}]</span></div>
        </div>
        
        <div class="property-group">
            <h4>State</h4>
            <div class="property"><span class="property-key">Clickable</span><span class="property-value">${element.clickable ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Enabled</span><span class="property-value">${element.enabled ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Focusable</span><span class="property-value">${element.focusable ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Focused</span><span class="property-value">${element.focused ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Scrollable</span><span class="property-value">${element.scrollable ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Selected</span><span class="property-value">${element.selected ? '✓' : '✗'}</span></div>
            <div class="property"><span class="property-key">Checkable</span><span class="property-value">${element.checkable ? '✓' : '✗'}</span></div>
            ${element.checkable ? `<div class="property"><span class="property-key">Checked</span><span class="property-value">${element.checked ? '✓' : '✗'}</span></div>` : ''}
        </div>
    `;
}

// Render accessibility summary
function renderA11ySummary() {
    if (!a11yReport) return;
    
    const summary = a11yReport.summary;
    const container = document.getElementById('a11ySummary');
    
    let scoreClass = 'excellent';
    let grade = 'A';
    if (summary.score < 90) { scoreClass = 'good'; grade = 'B'; }
    if (summary.score < 75) { scoreClass = 'fair'; grade = 'C'; }
    if (summary.score < 60) { scoreClass = 'poor'; grade = 'D'; }
    
    container.innerHTML = `
        <div class="score-display">
            <div class="score-circle ${scoreClass}">
                ${summary.score}
            </div>
            <div class="score-label">Accessibility Score (Grade: ${grade})</div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value error">${summary.errors}</div>
                <div class="stat-label">Errors</div>
            </div>
            <div class="stat-card">
                <div class="stat-value warning">${summary.warnings}</div>
                <div class="stat-label">Warnings</div>
            </div>
            <div class="stat-card">
                <div class="stat-value pass">${summary.passes}</div>
                <div class="stat-label">Passes</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${summary.total_elements}</div>
                <div class="stat-label">Elements</div>
            </div>
        </div>
    `;
}

// Render issue list
function renderIssueList() {
    if (!a11yReport) return;
    
    const container = document.getElementById('issueList');
    let html = '';
    
    if (a11yReport.issues.length > 0) {
        html += '<h3 style="color: #f85149; margin-bottom: 12px;">❌ Errors</h3>';
        a11yReport.issues.forEach(issue => {
            html += createIssueHTML(issue, 'error');
        });
    }
    
    if (a11yReport.warnings.length > 0) {
        html += '<h3 style="color: #d29922; margin: 20px 0 12px;">⚠️ Warnings</h3>';
        a11yReport.warnings.forEach(warning => {
            html += createIssueHTML(warning, 'warning');
        });
    }
    
    if (a11yReport.issues.length === 0 && a11yReport.warnings.length === 0) {
        html = '<p style="color: #3fb950; text-align: center; padding: 20px;">✅ No accessibility issues found!</p>';
    }
    
    container.innerHTML = html;
    
    // Add click handlers
    container.querySelectorAll('.issue-item').forEach(item => {
        item.addEventListener('click', () => {
            const index = parseInt(item.dataset.elementIndex);
            if (index !== null && index >= 0) {
                selectElement(index);
                switchTab('tree');
            }
        });
    });
}

// Create issue HTML
function createIssueHTML(issue, severity) {
    const icon = severity === 'error' ? '❌' : '⚠️';
    const category = getIssueCategory(issue.wcag);
    return `
        <div class="issue-item ${severity}" data-element-index="${issue.element_index}" data-category="${category}">
            <div class="issue-header">
                <span class="issue-icon">${icon}</span>
                <span class="issue-title">${issue.element}</span>
            </div>
            <div class="issue-wcag">${issue.wcag}</div>
            <div class="issue-description">${issue.issue}</div>
            <div class="issue-recommendation">💡 ${issue.recommendation}</div>
        </div>
    `;
}

// Get issue category for filtering
function getIssueCategory(wcag) {
    if (!wcag) return 'other';
    const w = wcag.toLowerCase();
    if (w.includes('3.3.1') || w.includes('3.3.2') || w.includes('label') || w.includes('input')) {
        return 'forms';
    }
    if (w.includes('1.1.1') || w.includes('non-text') || w.includes('image')) {
        return 'images';
    }
    if (w.includes('2.5.5') || w.includes('target size')) {
        return 'touch';
    }
    if (w.includes('2.4.7') || w.includes('focus') || w.includes('2.4.3') || w.includes('2.1.')) {
        return 'focus';
    }
    if (w.includes('1.3.1') || w.includes('heading') || w.includes('info and relationships')) {
        return 'headings';
    }
    return 'other';
}

// Filter issues by category
function filterIssues(category) {
    const items = document.querySelectorAll('.issue-item');
    items.forEach(item => {
        if (category === 'all' || item.dataset.category === category) {
            item.classList.remove('hidden');
        } else {
            item.classList.add('hidden');
        }
    });

    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.filter === category);
    });
}

// Update accessibility indicators
function updateA11yIndicators() {
    renderTree();
    renderOverlays();
}

// Update stats
function updateStats() {
    if (!uiData) return;
    
    document.getElementById('elementCount').textContent = uiData.elements.length;
    
    if (a11yReport) {
        document.getElementById('a11yScore').textContent = a11yReport.summary.score + '/100';
    }
}

// Switch tabs
function switchTab(tab) {
    currentTab = tab;
    
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tab);
    });
    
    document.getElementById('treeContainer').style.display = tab === 'tree' ? 'block' : 'none';
    document.getElementById('a11yContainer').classList.toggle('active', tab === 'a11y');
}

// Search functionality
document.getElementById('searchBox').addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase();
    document.querySelectorAll('.tree-node').forEach((node, index) => {
        const element = uiData.elements[index];
        const matches = 
            element.class.toLowerCase().includes(query) ||
            (element.id && element.id.toLowerCase().includes(query)) ||
            (element.desc && element.desc.toLowerCase().includes(query)) ||
            (element.text && element.text.toLowerCase().includes(query));
        
        node.style.display = matches ? 'block' : 'none';
        node.classList.toggle('highlighted', matches && query.length > 0);
    });
});

// Tab buttons
document.querySelectorAll('.tab-button').forEach(btn => {
    btn.addEventListener('click', () => {
        switchTab(btn.dataset.tab);
    });
});

// Expand/Collapse all buttons
document.getElementById('expandAllBtn').addEventListener('click', expandAllNodes);
document.getElementById('collapseAllBtn').addEventListener('click', collapseAllNodes);

// Filter buttons for accessibility issues
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        filterIssues(btn.dataset.filter);
    });
});

// Toggle overlays
document.getElementById('toggleOverlayBtn').addEventListener('click', (e) => {
    showOverlays = !showOverlays;
    e.target.classList.toggle('active', showOverlays);
    renderOverlays();
});

// Refresh - runs full refresh via API
document.getElementById('refreshBtn').addEventListener('click', async () => {
    const btn = document.getElementById('refreshBtn');
    btn.disabled = true;
    btn.textContent = '⏳ Capturing...';

    try {
        const response = await fetch('/api/refresh', { method: 'POST' });
        const result = await response.json();

        if (result.success) {
            btn.textContent = '✅ Done!';
            await loadUIData();
            await loadA11yReport();
            document.getElementById('screenshot').src = 'screen.png?' + Date.now();
        } else {
            btn.textContent = '❌ Failed';
            console.error('Refresh failed:', result);
        }
    } catch (error) {
        console.error('Refresh failed:', error);
        btn.textContent = '❌ Error';
    } finally {
        setTimeout(() => {
            btn.disabled = false;
            btn.textContent = '🔄 Refresh';
        }, 1500);
    }
});

// Run accessibility check
document.getElementById('runA11yBtn').addEventListener('click', async () => {
    const btn = document.getElementById('runA11yBtn');
    btn.disabled = true;
    btn.textContent = '⏳ Running...';
    
    try {
        // Trigger Python script
        await fetch('/run-a11y-check');
        await loadA11yReport();
        switchTab('a11y');
    } catch (error) {
        console.error('A11y check failed:', error);
        alert('Please run: python3 wcag_inspector.py');
    } finally {
        btn.disabled = false;
        btn.textContent = '♿ Run A11y Check';
    }
});

// Screenshot
document.getElementById('screenshotBtn').addEventListener('click', () => {
    const img = document.getElementById('screenshot');
    const link = document.createElement('a');
    link.href = img.src;
    link.download = 'screenshot.png';
    link.click();
});

// Load screenshot
document.getElementById('screenshot').src = 'screen.png';
document.getElementById('screenshot').onload = () => {
    renderOverlays();
};

// Initialize
loadUIData();
loadA11yReport();
