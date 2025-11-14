# Phase 3: Frontend Visual Indicators - Implementation Guide
**Version:** 1.7.5  
**Date:** October 30, 2025  
**Status:** Implementation Ready

## Overview
This document contains all frontend changes for Phase 3 of v1.7.5:
- Enhanced badge component with state + substatus visualization
- Manual substatus change buttons
- Updated rendering logic

## File to Modify
`/Users/petersprajc/razvoj3/SE/csirt_demo/templates/cim_app.html`

---

## Part 1: CSS Additions (Add to {% block extra_css %})

Find the existing CSS section and add these styles AFTER the existing styles (around line 400):

```css
/* =============================================================================
   v1.7.5: Enhanced State + Substatus Badges
   ============================================================================= */

/* Base badge component */
.state-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    transition: transform 0.2s, box-shadow 0.2s;
}

.state-badge-icon {
    font-size: 14px;
    line-height: 1;
}

.state-badge-text {
    line-height: 1;
}

/* Hover effect for badges with tooltips */
.state-badge[title]:hover {
    cursor: help;
    transform: scale(1.05);
    box-shadow: 0 2px 6px rgba(0,0,0,0.15);
}

/* Badge color schemes for different states/substatuses */
.badge-new {
    background: #e0e0e0;
    color: #424242;
}

.badge-open-in-progress {
    background: #bbdefb;
    color: #0d47a1;
}

.badge-open-awaiting-reporter {
    background: #c8e6c9;
    color: #1b5e20;
}

.badge-open-awaiting-reporter-overdue {
    background: #fff9c4;
    color: #f57f17;
    border: 1px solid #fbc02d;
}

.badge-open-awaiting-analyst {
    background: #ffcdd2;
    color: #b71c1c;
}

.badge-resolved {
    background: #dcedc8;
    color: #33691e;
}

.badge-hidden {
    background: #eeeeee;
    color: #9e9e9e;
}

/* =============================================================================
   v1.7.5: Manual Substatus Change Buttons
   ============================================================================= */

.substatus-actions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
    padding: 10px;
    background: #f8f9fa;
    border-radius: 6px;
}

.substatus-btn {
    padding: 6px 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    background: white;
}

.substatus-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.substatus-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
}

.substatus-btn-in-progress {
    border-color: #0d47a1;
    color: #0d47a1;
}

.substatus-btn-in-progress:hover:not(:disabled) {
    background: #bbdefb;
}

.substatus-btn-awaiting-reporter {
    border-color: #1b5e20;
    color: #1b5e20;
}

.substatus-btn-awaiting-reporter:hover:not(:disabled) {
    background: #c8e6c9;
}

.substatus-btn-awaiting-analyst {
    border-color: #b71c1c;
    color: #b71c1c;
}

.substatus-btn-awaiting-analyst:hover:not(:disabled) {
    background: #ffcdd2;
}
```

---

## Part 2: JavaScript Functions (Add to {% block scripts %})

Find the existing `<script>` section and add these functions BEFORE the closing `</script>` tag:

```javascript
// =============================================================================
// v1.7.5: Enhanced Badge Rendering
// =============================================================================

/**
 * Render state + substatus badge with proper styling and tooltip
 * @param {Object} caseData - Case object with status, substatus, and timestamps
 * @returns {string} HTML for the badge
 */
function renderStateBadge(caseData) {
    const state = (caseData.status || 'new').toLowerCase();
    const substatus = caseData.substatus ? caseData.substatus.toLowerCase() : null;
    
    let icon = '';
    let label = '';
    let cssClass = '';
    
    // Determine badge appearance based on state and substatus
    if (state === 'new') {
        icon = '🆕';
        label = 'NEW';
        cssClass = 'badge-new';
    } else if (state === 'open') {
        if (substatus === 'in_progress') {
            icon = '📂';
            label = 'In Progress';
            cssClass = 'badge-open-in-progress';
        } else if (substatus === 'awaiting_reporter') {
            icon = '✉️';
            label = 'Awaiting Reporter';
            // Check if overdue (>24h)
            const hours = calculateSubstatusDuration(caseData);
            cssClass = hours >= 24 
                ? 'badge-open-awaiting-reporter-overdue' 
                : 'badge-open-awaiting-reporter';
        } else if (substatus === 'awaiting_analyst') {
            icon = '⚠️';
            label = 'Awaiting Analyst';
            cssClass = 'badge-open-awaiting-analyst';
        } else {
            // OPEN with no substatus (shouldn't happen, but handle it)
            icon = '📂';
            label = 'OPEN';
            cssClass = 'badge-open-in-progress';
        }
    } else if (state === 'resolved') {
        icon = '✅';
        label = 'RESOLVED';
        cssClass = 'badge-resolved';
    } else if (state === 'hidden') {
        icon = '🚫';
        label = 'HIDDEN';
        cssClass = 'badge-hidden';
    } else {
        // Fallback for unknown states
        icon = '❓';
        label = state.toUpperCase();
        cssClass = 'badge-new';
    }
    
    // Build tooltip with duration and owner info
    const duration = formatDuration(caseData.status_changed_at || caseData.updated_at);
    const owner = caseData.owner_name || caseData.assigned_to || 'None';
    const changedBy = caseData.status_changed_by || 'System';
    
    const tooltip = `${label}\nDuration: ${duration}\nOwner: ${owner}\nLast changed by: ${changedBy}`;
    
    return `
        <span class="state-badge ${cssClass}" title="${escapeHtml(tooltip)}">
            <span class="state-badge-icon">${icon}</span>
            <span class="state-badge-text">${label}</span>
        </span>
    `;
}

/**
 * Calculate duration since substatus changed (in hours)
 * @param {Object} caseData - Case data with substatus_changed_at timestamp
 * @returns {number} Hours since substatus changed
 */
function calculateSubstatusDuration(caseData) {
    if (!caseData.substatus_changed_at) return 0;
    
    const now = new Date();
    const changed = new Date(caseData.substatus_changed_at);
    const diffMs = now - changed;
    const diffHours = diffMs / (1000 * 60 * 60);
    
    return Math.floor(diffHours);
}

/**
 * Format duration from timestamp to human-readable string
 * @param {string} timestamp - ISO timestamp
 * @returns {string} Formatted duration (e.g., "2d 3h" or "5h 30m")
 */
function formatDuration(timestamp) {
    if (!timestamp) return 'Unknown';
    
    const now = new Date();
    const past = new Date(timestamp);
    const diffMs = now - past;
    
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);
    
    if (diffDays > 0) {
        return `${diffDays}d ${diffHours % 24}h`;
    }
    if (diffHours > 0) {
        return `${diffHours}h ${diffMins % 60}m`;
    }
    return `${diffMins}m`;
}

// =============================================================================
// v1.7.5: Manual Substatus Change Functions
// =============================================================================

/**
 * Change case substatus manually
 * @param {string} cimNumber - Case number
 * @param {string} newSubstatus - Target substatus (in_progress, awaiting_reporter, awaiting_analyst)
 */
async function changeSubstatus(cimNumber, newSubstatus) {
    if (!currentUsername) {
        showToast('Please log in first', 'error');
        return;
    }
    
    try {
        const response = await fetch(`/api/cim/cases/${cimNumber}/change-state`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                new_substatus: newSubstatus,
                transition_type: 'manual',
                trigger: 'manual_substatus_change'
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to change substatus');
        }
        
        const result = await response.json();
        showToast(`Substatus changed to ${newSubstatus.replace('_', ' ')}`, 'success');
        
        // Refresh the page to show updated badge
        // In production, you'd update the badge dynamically
        setTimeout(() => location.reload(), 1000);
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

/**
 * Show substatus change buttons for OPEN cases
 * @param {string} cimNumber - Case number
 * @param {string} currentStatus - Current case status
 * @param {string} currentSubstatus - Current substatus
 * @returns {string} HTML for substatus buttons
 */
function renderSubstatusButtons(cimNumber, currentStatus, currentSubstatus) {
    if (currentStatus !== 'open') {
        return ''; // Only show for OPEN cases
    }
    
    return `
        <div class="substatus-actions">
            <button class="substatus-btn substatus-btn-in-progress" 
                    onclick="changeSubstatus('${cimNumber}', 'in_progress')"
                    ${currentSubstatus === 'in_progress' ? 'disabled' : ''}>
                📂 In Progress
            </button>
            <button class="substatus-btn substatus-btn-awaiting-reporter" 
                    onclick="changeSubstatus('${cimNumber}', 'awaiting_reporter')"
                    ${currentSubstatus === 'awaiting_reporter' ? 'disabled' : ''}>
                ✉️ Awaiting Reporter
            </button>
            <button class="substatus-btn substatus-btn-awaiting-analyst" 
                    onclick="changeSubstatus('${cimNumber}', 'awaiting_analyst')"
                    ${currentSubstatus === 'awaiting_analyst' ? 'disabled' : ''}>
                ⚠️ Awaiting Analyst
            </button>
        </div>
    `;
}
```

---

## Part 3: Update Case Table Rendering

Find the line in the table that renders the status badge (around line 515):

**FIND:**
```html
<span class="badge {{ case.status }}">{{ case.status.replace('_', ' ').title() }}</span>
```

**REPLACE WITH:**
```html
<!-- v1.7.5: Enhanced badge with state + substatus -->
<span id="badge-{{ case.cim_number }}">
    {{ render_state_badge(case) | safe }}
</span>
```

**Note:** This requires adding a Jinja2 function in Python. Alternatively, for faster implementation, use JavaScript to update badges on page load.

---

## Part 4: JavaScript Badge Update on Page Load

Add this to the existing `initializeCimPage()` function:

```javascript
function initializeCimPage() {
    setupBulkSelection();
    setupCaseExpansion();
    updateAllBadges();  // v1.7.5: Update badges with enhanced rendering
}

/**
 * Update all case badges on page load
 * This converts old-style badges to new enhanced badges
 */
function updateAllBadges() {
    // Get all case rows
    document.querySelectorAll('[data-case]').forEach(row => {
        const cimNumber = row.dataset.case;
        if (!cimNumber) return;
        
        // Find badge element
        const badgeContainer = document.querySelector(`#badge-${cimNumber}`);
        if (!badgeContainer) return;
        
        // Get case data from the row
        const caseData = extractCaseDataFromRow(cimNumber);
        
        // Render new badge
        badgeContainer.innerHTML = renderStateBadge(caseData);
    });
}

/**
 * Extract case data from the DOM for badge rendering
 * @param {string} cimNumber - Case number
 * @returns {Object} Case data object
 */
function extractCaseDataFromRow(cimNumber) {
    // Try to get data from the old badge
    const oldBadge = document.querySelector(`#badge-${cimNumber} .badge`);
    const status = oldBadge ? oldBadge.className.replace('badge ', '').trim() : 'new';
    
    // Try to get owner info
    const ownerSpan = document.getElementById(`owner-${cimNumber}`);
    const owner = ownerSpan ? ownerSpan.textContent.trim() : 'None';
    
    // For now, we don't have substatus data in the template
    // This will be populated from API calls or server-side rendering
    return {
        cim_number: cimNumber,
        status: status,
        substatus: null, // Will be populated when backend sends it
        owner_name: owner !== 'nobody' ? owner : null,
        status_changed_at: null, // Will be populated when backend sends it
        substatus_changed_at: null
    };
}
```

---

## Part 5: Backend Update Required

To fully implement Phase 3, the backend needs to send substatus data when rendering the case list.

**File:** `/Users/petersprajc/razvoj3/SE/csirt_demo/cim_routes.py`

**Find the `cim_app()` route** and update it to include substatus data:

```python
@app.route('/cim')
def cim_app():
    """CIM case management dashboard"""
    # ... existing code ...
    
    cases = query.order_by(CIMCase.created_at.desc()).all()
    
    # v1.7.5: Calculate substatus duration for awaiting_reporter cases
    for case in cases:
        if case.substatus == 'awaiting_reporter' and case.substatus_changed_at:
            duration = datetime.utcnow() - case.substatus_changed_at
            case.substatus_duration_hours = duration.total_seconds() / 3600
    
    # ... rest of existing code ...
```

---

## Implementation Steps

### Step 1: Add CSS
1. Open `/Users/petersprajc/razvoj3/SE/csirt_demo/templates/cim_app.html`
2. Find the `{% block extra_css %}` section
3. Add the CSS from Part 1 at the end of the style block

### Step 2: Add JavaScript Functions
1. Find the `{% block scripts %}` section
2. Add the JavaScript from Part 2 before the closing `</script>` tag

### Step 3: Update Badge Rendering
1. Keep the existing badge HTML for now
2. Add the `updateAllBadges()` call to `initializeCimPage()`
3. This will progressively enhance existing badges

### Step 4: Update Backend (Optional for Phase 3)
1. Update `cim_routes.py` to send substatus data (from Part 5)
2. This enables full badge functionality

### Step 5: Test
1. Restart the Flask app
2. Open http://localhost:5002/cim
3. Verify badges show state + substatus
4. Test on different case states

---

## Testing Checklist

- [ ] NEW badge renders correctly (gray)
- [ ] OPEN / In Progress badge renders (blue)
- [ ] OPEN / Awaiting Reporter badge renders (green)
- [ ] OPEN / Awaiting Reporter overdue badge renders (yellow) after 24h
- [ ] OPEN / Awaiting Analyst badge renders (red)
- [ ] RESOLVED badge renders (light green)
- [ ] HIDDEN badge renders (gray)
- [ ] Hover tooltips show duration and owner info
- [ ] Manual substatus buttons work (when implemented)
- [ ] No console errors
- [ ] Mobile responsive

---

## Next Steps

After Phase 3 is complete, move to:
- **Phase 4**: State History Timeline UI
- **Phase 5**: Automation & Testing

---

**Status:** ✅ Implementation Ready  
**Estimated Time:** 2-3 hours  
**Dependencies:** Phase 2 (Backend) must be complete
