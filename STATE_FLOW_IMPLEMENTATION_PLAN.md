# State Flow Diagram - Implementation Plan
**Version:** 1.8.0 (Planned)  
**Created:** November 12, 2025  
**Status:** 📋 PLANNING PHASE - DO NOT IMPLEMENT YET

---

## 🎯 Project Goal

Create a comprehensive, interactive state flow visualization system that shows:
- Current state and substatus of each case
- Available transitions from current state
- Visual indicators for workflow status
- State history and audit trail
- Automated workflow hints and suggestions

---

## 📊 Scope Overview

### What We're Building

1. **Visual State Flow Component** - Interactive diagram showing possible transitions
2. **Enhanced Status Badges** - Color-coded, icon-rich status indicators
3. **State Transition UI** - Clear buttons for allowed actions only
4. **History Timeline** - Visual timeline of all state changes
5. **Workflow Indicators** - Show what happens next and available actions
6. **Validation Feedback** - Clear error messages for invalid transitions

### What We're NOT Building (Out of Scope)

- Custom workflow designer (use fixed workflow)
- Role-based workflow permissions (future enhancement)
- SLA/timer tracking (future enhancement)
- Advanced automation rules (use existing automatic transitions)

---

## 🏗️ Implementation Phases

We'll break this into **6 phases**, each with small, testable steps:

1. **Phase 1:** Backend State Flow API (2-3 hours)
2. **Phase 2:** Enhanced Status Badges (1 hour)
3. **Phase 3:** State Transition UI Component (2-3 hours)
4. **Phase 4:** Visual Flow Diagram (3-4 hours)
5. **Phase 5:** History Timeline Component (2 hours)
6. **Phase 6:** Testing & Documentation (1-2 hours)

**Total Estimated Time:** 11-15 hours

---

## 📋 PHASE 1: Backend State Flow API

### Goals
- Create API endpoints to get available transitions
- Add helper functions for UI components
- Ensure proper state metadata in responses

### Step 1.1: Create State Flow Metadata Function
**File:** `state_manager.py`  
**Time:** 20 minutes

**Task:**
```python
def get_available_transitions(cim_number):
    """
    Get all valid transitions for a case from its current state
    
    Returns:
        {
            'current': {
                'state': 'open',
                'substatus': 'in_progress',
                'state_icon': '🟢',
                'substatus_icon': '⚙️'
            },
            'available_states': ['resolved', 'hidden'],
            'available_substatuses': ['awaiting_reporter', 'awaiting_analyst'],
            'available_actions': [
                {'action': 'resolve', 'label': 'Resolve Case', 'target_state': 'resolved'},
                {'action': 'send_reply', 'label': 'Send Reply', 'target_substatus': 'awaiting_reporter'},
                ...
            ]
        }
    """
    pass  # Implementation here
```

**What to implement:**
- [ ] Get current case state/substatus
- [ ] Look up allowed transitions from ALLOWED_STATE_TRANSITIONS
- [ ] Look up allowed substatus transitions from ALLOWED_SUBSTATUS_TRANSITIONS
- [ ] Map transitions to user-friendly action labels
- [ ] Add icons for each state/substatus
- [ ] Return complete metadata dict

**Test:**
```python
# Test with different states
result = get_available_transitions('CIM-2025-04523')
assert 'current' in result
assert 'available_actions' in result
```

---

### Step 1.2: Add State Icons and Colors Mapping
**File:** `state_manager.py`  
**Time:** 15 minutes

**Task:**
```python
STATE_METADATA = {
    'new': {
        'icon': '📨',
        'badge': '🆕 NEW',
        'color': 'blue',
        'description': 'New case waiting to be taken'
    },
    'open': {
        'icon': '📂',
        'badge': '🟢 OPEN',
        'color': 'green',
        'description': 'Case being actively worked'
    },
    'resolved': {
        'icon': '✓',
        'badge': '✅ RESOLVED',
        'color': 'success',
        'description': 'Issue addressed, awaiting closure'
    },
    'closed': {
        'icon': '🔒',
        'badge': '⚫ CLOSED',
        'color': 'gray',
        'description': 'Case archived and finalized'
    },
    'hidden': {
        'icon': '⛔',
        'badge': '🚫 HIDDEN',
        'color': 'red',
        'description': 'Rejected or spam'
    }
}

SUBSTATUS_METADATA = {
    'in_progress': {
        'icon': '⚙️',
        'badge': '🔄 Working',
        'color': 'info',
        'description': 'Analyst actively working'
    },
    'awaiting_reporter': {
        'icon': '⏳',
        'badge': '⏸️ Waiting',
        'color': 'warning',
        'description': 'Waiting for reporter response'
    },
    'awaiting_analyst': {
        'icon': '🔔',
        'badge': '🔔 Needs Review',
        'color': 'primary',
        'description': 'Reporter replied, needs attention'
    }
}
```

**What to implement:**
- [ ] Add STATE_METADATA dictionary
- [ ] Add SUBSTATUS_METADATA dictionary
- [ ] Create helper function `get_state_metadata(state)`
- [ ] Create helper function `get_substatus_metadata(substatus)`

**Test:**
```python
meta = get_state_metadata('open')
assert meta['icon'] == '📂'
assert meta['color'] == 'green'
```

---

### Step 1.3: Create API Endpoint for Available Transitions
**File:** `cim_routes.py`  
**Time:** 20 minutes

**Task:**
```python
@app.route('/api/cim/cases/<cim_number>/available-transitions', methods=['GET'])
def get_case_available_transitions(cim_number):
    """Get available state transitions for a case"""
    from state_manager import get_available_transitions
    
    result = get_available_transitions(cim_number)
    if not result:
        return jsonify({'error': 'Case not found'}), 404
    
    return jsonify(result)
```

**What to implement:**
- [ ] Create GET endpoint
- [ ] Call state_manager.get_available_transitions()
- [ ] Return JSON response
- [ ] Handle case not found
- [ ] Add error handling

**Test:**
```bash
curl http://localhost:5000/api/cim/cases/CIM-2025-04523/available-transitions
```

---

### Step 1.4: Add Transition Metadata to Case Detail API
**File:** `cim_routes.py`  
**Time:** 15 minutes

**Task:**
Enhance existing `/api/cim/cases/<cim_number>` endpoint to include:
```python
# Add to response
response['state_metadata'] = {
    'current_state': get_state_metadata(case.status),
    'current_substatus': get_substatus_metadata(case.substatus),
    'available_transitions': get_available_transitions(cim_number),
    'linked_incident': case.linked_inc,
    'escalation_date': case.escalation_date.isoformat() if case.escalation_date else None
}
```

**What to implement:**
- [ ] Find existing case detail endpoint
- [ ] Add state_metadata to response
- [ ] Include linked incident info
- [ ] Test with existing UI

**Test:**
Open case detail page and verify metadata appears in API response.

---

### Step 1.5: Create State Transition Validation Endpoint
**File:** `cim_routes.py`  
**Time:** 20 minutes

**Task:**
```python
@app.route('/api/cim/cases/<cim_number>/validate-transition', methods=['POST'])
def validate_case_transition(cim_number):
    """
    Validate if a transition is allowed before executing
    
    POST body: {
        'target_state': 'resolved',
        'target_substatus': null
    }
    
    Returns: {
        'valid': true/false,
        'error': 'error message if invalid',
        'would_trigger': 'What would happen (e.g., substatus cleared)'
    }
    """
    pass
```

**What to implement:**
- [ ] Extract target state/substatus from request
- [ ] Call validation functions
- [ ] Return validation result with helpful messages
- [ ] Don't actually change state (just validate)

**Test:**
```python
# Valid transition
POST /api/cim/cases/CIM-2025-04523/validate-transition
{"target_state": "resolved"}
→ {"valid": true}

# Invalid transition
POST /api/cim/cases/CIM-2025-04523/validate-transition
{"target_state": "closed"}  # Can't go from NEW to CLOSED
→ {"valid": false, "error": "Transition from new to closed not allowed"}
```

---

## 📋 PHASE 2: Enhanced Status Badges

### Goals
- Create reusable badge components
- Add icons and colors to status display
- Make badges visually consistent

### Step 2.1: Create CSS Classes for Status Badges
**File:** `static/css/styles.css` (or create new file)  
**Time:** 20 minutes

**Task:**
```css
/* State badges */
.badge-state {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 12px;
    border-radius: 12px;
    font-weight: 600;
    font-size: 0.85rem;
}

.badge-state-new { background: #3b82f6; color: white; }
.badge-state-open { background: #22c55e; color: white; }
.badge-state-resolved { background: #10b981; color: white; }
.badge-state-closed { background: #6b7280; color: white; }
.badge-state-hidden { background: #ef4444; color: white; }

/* Substatus badges */
.badge-substatus {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 8px;
    font-weight: 500;
    font-size: 0.75rem;
}

.badge-substatus-in-progress { background: #60a5fa; color: white; }
.badge-substatus-awaiting-reporter { background: #fbbf24; color: #92400e; }
.badge-substatus-awaiting-analyst { background: #818cf8; color: white; }
```

**What to implement:**
- [ ] Create badge base styles
- [ ] Add color classes for each state
- [ ] Add color classes for each substatus
- [ ] Make responsive for mobile
- [ ] Add hover effects

**Test:**
Create sample HTML to verify all badge styles render correctly.

---

### Step 2.2: Create Status Badge HTML Template
**File:** `templates/components/status_badge.html` (new file)  
**Time:** 15 minutes

**Task:**
```html
<!-- Status Badge Component -->
<div class="status-display">
    <span class="badge-state badge-state-{{ status|lower }}">
        <span class="badge-icon">{{ state_icon }}</span>
        <span class="badge-label">{{ status|upper }}</span>
    </span>
    
    {% if substatus %}
    <span class="badge-substatus badge-substatus-{{ substatus|replace('_', '-') }}">
        <span class="badge-icon">{{ substatus_icon }}</span>
        <span class="badge-label">{{ substatus|replace('_', ' ')|title }}</span>
    </span>
    {% endif %}
    
    {% if linked_inc %}
    <span class="badge-link">
        <span class="icon">🔗</span>
        <a href="/inc/{{ linked_inc }}">{{ linked_inc }}</a>
    </span>
    {% endif %}
</div>
```

**What to implement:**
- [ ] Create reusable template component
- [ ] Add conditional rendering for substatus
- [ ] Add linked incident badge
- [ ] Include icons
- [ ] Make it includable from other templates

**Test:**
Include in case list and verify badges display correctly.

---

### Step 2.3: Update Case List to Use New Badges
**File:** `templates/cim_app.html`  
**Time:** 15 minutes

**Task:**
Replace existing status display with:
```html
<!-- Before -->
<span>{{ case.status }}</span>

<!-- After -->
{% include 'components/status_badge.html' with 
    status=case.status,
    substatus=case.substatus,
    state_icon=case_state_metadata[case.status].icon,
    substatus_icon=case_substatus_metadata[case.substatus].icon if case.substatus else '',
    linked_inc=case.linked_inc
%}
```

**What to implement:**
- [ ] Find all status displays in case list
- [ ] Replace with badge component
- [ ] Pass metadata from backend
- [ ] Test responsive layout

**Test:**
View case list page and verify all badges display correctly.

---

### Step 2.4: Update Case Detail to Use New Badges
**File:** `templates/cim_detail.html`  
**Time:** 10 minutes

**Task:**
Same as Step 2.3 but for case detail page.

**What to implement:**
- [ ] Find status display in case detail header
- [ ] Replace with badge component
- [ ] Ensure larger size for detail view
- [ ] Add tooltips with descriptions

**Test:**
Open case detail and verify badge displays correctly.

---

## 📋 PHASE 3: State Transition UI Component

### Goals
- Show only valid transition buttons
- Disable invalid actions
- Provide clear action labels
- Add confirmation dialogs for critical actions

### Step 3.1: Create Action Buttons Template
**File:** `templates/components/state_actions.html` (new file)  
**Time:** 25 minutes

**Task:**
```html
<!-- State Action Buttons Component -->
<div class="state-actions">
    <div class="action-group">
        <h4>Available Actions</h4>
        
        {% for action in available_actions %}
        <button 
            class="btn btn-{{ action.color }} action-btn"
            data-action="{{ action.action }}"
            data-target-state="{{ action.target_state }}"
            data-target-substatus="{{ action.target_substatus }}"
            onclick="handleStateAction(this)"
        >
            <span class="icon">{{ action.icon }}</span>
            <span class="label">{{ action.label }}</span>
        </button>
        {% endfor %}
    </div>
    
    <div class="action-hints">
        <p class="hint-text">
            {{ state_hint }}
        </p>
    </div>
</div>
```

**What to implement:**
- [ ] Create action buttons template
- [ ] Loop through available_actions from API
- [ ] Add data attributes for state/substatus
- [ ] Add click handlers
- [ ] Style buttons by action type

**Test:**
Include in case detail and verify only valid actions show.

---

### Step 3.2: Create JavaScript State Action Handler
**File:** `static/js/state_actions.js` (new file)  
**Time:** 30 minutes

**Task:**
```javascript
function handleStateAction(button) {
    const action = button.dataset.action;
    const targetState = button.dataset.targetState;
    const targetSubstatus = button.dataset.targetSubstatus;
    const cimNumber = getCimNumberFromPage();
    
    // Confirm critical actions
    if (action === 'reject' || action === 'close') {
        if (!confirm(`Are you sure you want to ${action} this case?`)) {
            return;
        }
    }
    
    // Execute state change
    changeState(cimNumber, targetState, targetSubstatus, action);
}

async function changeState(cimNumber, state, substatus, action) {
    // Show loading
    // Call API
    // Update UI
    // Refresh page or update inline
}
```

**What to implement:**
- [ ] Create handleStateAction function
- [ ] Add confirmation dialogs for critical actions
- [ ] Call state transition API
- [ ] Handle success/error responses
- [ ] Update UI after transition
- [ ] Show success/error messages

**Test:**
Click action buttons and verify:
- Confirmation dialogs appear for critical actions
- State changes correctly
- UI updates after transition

---

### Step 3.3: Add State Transition API Call
**File:** `static/js/state_actions.js`  
**Time:** 20 minutes

**Task:**
```javascript
async function transitionState(cimNumber, params) {
    const response = await fetch(
        `/api/cim/cases/${cimNumber}/change-state`,
        {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(params)
        }
    );
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.message || 'State transition failed');
    }
    
    return await response.json();
}
```

**What to implement:**
- [ ] Create API call function
- [ ] Handle response parsing
- [ ] Handle errors gracefully
- [ ] Return result

**Test:**
Call from console and verify API responds correctly.

---

### Step 3.4: Update Case Detail Page with Action Buttons
**File:** `templates/cim_detail.html`  
**Time:** 15 minutes

**Task:**
Add action buttons section:
```html
<div class="case-actions-panel">
    {% include 'components/state_actions.html' with
        available_actions=case_metadata.available_transitions.available_actions,
        current_state=case.status,
        state_hint=get_state_hint(case)
    %}
</div>
```

**What to implement:**
- [ ] Add actions panel to case detail
- [ ] Pass available actions from backend
- [ ] Position appropriately in layout
- [ ] Make responsive for mobile

**Test:**
Open case detail and verify action buttons appear and work.

---

## 📋 PHASE 4: Visual Flow Diagram

### Goals
- Create interactive state flow visualization
- Show current position in workflow
- Highlight available paths
- Make it clickable for transitions

### Step 4.1: Choose Visualization Library
**Time:** 15 minutes (Research)

**Options:**
1. **D3.js** - Most flexible, custom control
2. **Mermaid.js** - Simple, Markdown-like syntax
3. **Cytoscape.js** - Graph visualization
4. **Custom SVG** - Full control, more work

**Recommendation:** Start with **Mermaid.js** for quick prototype, can upgrade to D3 later.

**Task:**
- [ ] Review library options
- [ ] Test simple example
- [ ] Choose best fit for project
- [ ] Add library to project

---

### Step 4.2: Create Mermaid Flow Diagram Template
**File:** `templates/components/state_flow_diagram.html` (new file)  
**Time:** 30 minutes

**Task:**
```html
<div class="state-flow-diagram">
    <div class="mermaid">
    graph TD
        NEW[📨 NEW] -->|Take| OPEN[🟢 OPEN]
        NEW -->|Reject| HIDDEN[🚫 HIDDEN]
        OPEN -->|Resolve| RESOLVED[✅ RESOLVED]
        OPEN -->|Reject| HIDDEN
        RESOLVED -->|Reopen| OPEN
        RESOLVED -->|Close| CLOSED[⚫ CLOSED]
        
        %% Highlight current state
        class {{ current_state }} current-state
        
        %% Highlight available transitions
        {% for action in available_actions %}
        class {{ action.target_state }} available-state
        {% endfor %}
    </div>
</div>

<style>
    .current-state {
        fill: #fbbf24 !important;
        stroke: #f59e0b !important;
        stroke-width: 3px !important;
    }
    .available-state {
        stroke: #22c55e !important;
        stroke-width: 2px !important;
    }
</style>
```

**What to implement:**
- [ ] Create Mermaid diagram template
- [ ] Add state nodes with icons
- [ ] Add transition edges
- [ ] Highlight current state
- [ ] Highlight available transitions
- [ ] Add CSS for styling

**Test:**
Include in case detail and verify diagram renders.

---

### Step 4.3: Add Substatus Flow Sub-Diagram
**File:** `templates/components/state_flow_diagram.html`  
**Time:** 20 minutes

**Task:**
Add expandable substatus diagram for OPEN state:
```html
<div class="substatus-flow" {% if current_state != 'open' %}style="display:none"{% endif %}>
    <h4>OPEN State Workflow</h4>
    <div class="mermaid">
    graph LR
        IP[⚙️ In Progress] -->|Send Email| AR[⏳ Awaiting Reporter]
        AR -->|Reply Received| AA[🔔 Awaiting Analyst]
        AA -->|Review| IP
        
        class {{ current_substatus }} current-substatus
    </div>
</div>
```

**What to implement:**
- [ ] Add substatus diagram
- [ ] Show only when state = OPEN
- [ ] Highlight current substatus
- [ ] Make expandable/collapsible

**Test:**
View OPEN cases and verify substatus diagram shows.

---

### Step 4.4: Make Diagram Interactive (Click to Transition)
**File:** `static/js/flow_diagram.js` (new file)  
**Time:** 25 minutes

**Task:**
```javascript
// Make diagram nodes clickable
document.querySelectorAll('.state-flow-diagram .available-state').forEach(node => {
    node.style.cursor = 'pointer';
    node.addEventListener('click', function() {
        const targetState = this.id;
        if (confirm(`Transition to ${targetState}?`)) {
            transitionState(cimNumber, {target_state: targetState});
        }
    });
});
```

**What to implement:**
- [ ] Add click handlers to available states
- [ ] Show confirmation dialog
- [ ] Execute transition
- [ ] Update diagram after transition
- [ ] Disable click on unavailable states

**Test:**
Click on available states and verify transition works.

---

### Step 4.5: Add Diagram to Case Detail Page
**File:** `templates/cim_detail.html`  
**Time:** 10 minutes

**Task:**
Add flow diagram section:
```html
<div class="case-workflow-panel">
    <h3>Workflow Status</h3>
    {% include 'components/state_flow_diagram.html' with
        current_state=case.status,
        current_substatus=case.substatus,
        available_actions=case_metadata.available_transitions.available_actions
    %}
</div>
```

**What to implement:**
- [ ] Add diagram section to page
- [ ] Position in layout
- [ ] Make collapsible
- [ ] Add help text

**Test:**
Open case detail and verify diagram displays.

---

## 📋 PHASE 5: History Timeline Component

### Goals
- Visual timeline of all state changes
- Show who did what and when
- Display transition reasons
- Show duration in each state

### Step 5.1: Create Timeline Component Template
**File:** `templates/components/state_timeline.html` (new file)  
**Time:** 30 minutes

**Task:**
```html
<div class="state-timeline">
    <h4>State History</h4>
    
    {% for history in state_history %}
    <div class="timeline-entry">
        <div class="timeline-marker">
            <span class="icon">{{ history.icon }}</span>
        </div>
        
        <div class="timeline-content">
            <div class="timeline-header">
                <span class="transition">
                    {{ history.previous_state }} → {{ history.new_state }}
                </span>
                {% if history.previous_substatus or history.new_substatus %}
                <span class="substatus-change">
                    ({{ history.previous_substatus or 'none' }} → {{ history.new_substatus or 'none' }})
                </span>
                {% endif %}
                
                <span class="timestamp">{{ history.changed_at|format_datetime }}</span>
            </div>
            
            <div class="timeline-body">
                <p class="actor">By: {{ history.changed_by_name }}</p>
                <p class="trigger">Trigger: {{ history.trigger }}</p>
                {% if history.reason_comment %}
                <p class="reason">{{ history.reason_comment }}</p>
                {% endif %}
                {% if history.duration_in_previous %}
                <p class="duration">
                    Duration in {{ history.previous_state }}: 
                    {{ history.duration_in_previous|format_duration }}
                </p>
                {% endif %}
            </div>
        </div>
    </div>
    {% endfor %}
</div>
```

**What to implement:**
- [ ] Create timeline template
- [ ] Loop through state history
- [ ] Show state transitions
- [ ] Show substatus changes
- [ ] Display metadata (who, when, why)
- [ ] Format durations nicely

**Test:**
Include in case detail with sample data.

---

### Step 5.2: Create Timeline CSS Styles
**File:** `static/css/timeline.css` (new file)  
**Time:** 20 minutes

**Task:**
```css
.state-timeline {
    position: relative;
    padding-left: 40px;
}

.state-timeline::before {
    content: '';
    position: absolute;
    left: 20px;
    top: 0;
    bottom: 0;
    width: 2px;
    background: #e5e7eb;
}

.timeline-entry {
    position: relative;
    margin-bottom: 24px;
}

.timeline-marker {
    position: absolute;
    left: -28px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: white;
    border: 2px solid #3b82f6;
    display: flex;
    align-items: center;
    justify-content: center;
}

.timeline-content {
    background: #f9fafb;
    padding: 12px 16px;
    border-radius: 8px;
    border-left: 3px solid #3b82f6;
}

/* Add more styles... */
```

**What to implement:**
- [ ] Create timeline vertical line
- [ ] Style timeline markers (circles)
- [ ] Style timeline entries
- [ ] Add hover effects
- [ ] Make responsive

**Test:**
View timeline and verify styles look good.

---

### Step 5.3: Add State History API Endpoint
**File:** `cim_routes.py`  
**Time:** 15 minutes

**Task:**
```python
@app.route('/api/cim/cases/<cim_number>/state-history', methods=['GET'])
def get_case_state_history(cim_number):
    """Get state change history for a case"""
    from state_manager import get_case_history
    from models import User
    
    history = get_case_history(cim_number, limit=50)
    
    # Enrich with user names
    result = []
    for entry in history:
        user = User.query.get(entry.changed_by)
        result.append({
            'previous_state': entry.previous_state,
            'new_state': entry.new_state,
            'previous_substatus': entry.previous_substatus,
            'new_substatus': entry.new_substatus,
            'changed_by': entry.changed_by,
            'changed_by_name': user.full_name if user else entry.changed_by,
            'changed_at': entry.changed_at.isoformat(),
            'transition_type': entry.transition_type,
            'trigger': entry.trigger,
            'reason_comment': entry.reason_comment,
            'duration_in_previous': entry.duration_in_previous,
            'icon': get_transition_icon(entry.transition_type)
        })
    
    return jsonify({'history': result})
```

**What to implement:**
- [ ] Create API endpoint
- [ ] Get state history from database
- [ ] Enrich with user names
- [ ] Add transition icons
- [ ] Return formatted JSON

**Test:**
```bash
curl http://localhost:5000/api/cim/cases/CIM-2025-04523/state-history
```

---

### Step 5.4: Add Timeline to Case Detail Page
**File:** `templates/cim_detail.html`  
**Time:** 10 minutes

**Task:**
```html
<div class="case-history-panel">
    <h3>Timeline</h3>
    {% include 'components/state_timeline.html' with
        state_history=case.state_history
    %}
</div>
```

**What to implement:**
- [ ] Add timeline section
- [ ] Pass state history from backend
- [ ] Make collapsible
- [ ] Add "Show More" for long histories

**Test:**
Open case with history and verify timeline displays.

---

### Step 5.5: Add Duration Formatting Helper
**File:** `utils/formatters.py` (new file)  
**Time:** 15 minutes

**Task:**
```python
def format_duration(seconds):
    """
    Format duration in human-readable form
    
    Examples:
        30 → "30 seconds"
        3600 → "1 hour"
        86400 → "1 day"
        90000 → "1 day, 1 hour"
    """
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''}"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''}"
    else:
        days = seconds // 86400
        hours = (seconds % 86400) // 3600
        if hours > 0:
            return f"{days} day{'s' if days > 1 else ''}, {hours} hour{'s' if hours > 1 else ''}"
        return f"{days} day{'s' if days > 1 else ''}"
```

**What to implement:**
- [ ] Create duration formatter
- [ ] Handle different time units
- [ ] Make pluralization work
- [ ] Register as Jinja filter

**Test:**
```python
assert format_duration(30) == "30 seconds"
assert format_duration(3600) == "1 hour"
assert format_duration(90000) == "1 day, 1 hour"
```

---

## 📋 PHASE 6: Testing & Documentation

### Goals
- Test all components
- Document new features
- Create user guide
- Update README

### Step 6.1: Component Testing
**Time:** 30 minutes

**Test Cases:**

✅ **State Transition Tests**
- [ ] Take NEW case → becomes OPEN/in_progress
- [ ] Send reply from OPEN → becomes OPEN/awaiting_reporter
- [ ] Receive email on RESOLVED → reopens to OPEN/awaiting_analyst
- [ ] Reject case from NEW → becomes HIDDEN
- [ ] Resolve case from OPEN → becomes RESOLVED
- [ ] Close case from RESOLVED → becomes CLOSED
- [ ] Try invalid transition → shows error

✅ **UI Component Tests**
- [ ] Status badges display correctly for all states
- [ ] Substatus badges show only for OPEN state
- [ ] Action buttons show only valid transitions
- [ ] Flow diagram highlights current state
- [ ] Timeline shows all history entries
- [ ] Linked incident badge appears when linked

✅ **API Tests**
- [ ] GET available-transitions returns correct actions
- [ ] POST change-state executes transition
- [ ] POST validate-transition validates correctly
- [ ] GET state-history returns complete history

---

### Step 6.2: Create User Guide
**File:** `docs/STATE_FLOW_USER_GUIDE.md` (new file)  
**Time:** 30 minutes

**Task:**
Create comprehensive user guide covering:
- [ ] How to read status badges
- [ ] What each state means
- [ ] How to transition between states
- [ ] How to read the flow diagram
- [ ] How to interpret the timeline
- [ ] Common workflows (examples)
- [ ] Troubleshooting

---

### Step 6.3: Update Main Documentation
**File:** `v1.7.9_COMPLETE_DOCUMENTATION.md` (or latest version)  
**Time:** 20 minutes

**Task:**
Add section covering:
- [ ] v1.8.0 State Flow Visualization feature
- [ ] New UI components
- [ ] API endpoints
- [ ] Configuration options
- [ ] Migration notes (if any)

---

### Step 6.4: Create Video Demo (Optional)
**Time:** 30 minutes

**Task:**
Record short video showing:
- [ ] State badges in action
- [ ] Using action buttons to change state
- [ ] Viewing flow diagram
- [ ] Reading timeline history
- [ ] Common workflows

---

## 🎯 Success Criteria

### Must Have (MVP)
- ✅ Enhanced status badges with icons and colors
- ✅ Action buttons showing only valid transitions
- ✅ Basic flow diagram showing available paths
- ✅ State history timeline
- ✅ API endpoints for transitions and history

### Nice to Have (Future)
- 🔜 Interactive flow diagram (click to transition)
- 🔜 Real-time updates on state changes
- 🔜 Email notifications on state changes
- 🔜 SLA timer indicators
- 🔜 Advanced workflow designer
- 🔜 Role-based transition permissions

---

## 📊 Progress Tracking

Use this checklist to track implementation:

```
PHASE 1: Backend State Flow API
[ ] Step 1.1: Create State Flow Metadata Function
[ ] Step 1.2: Add State Icons and Colors Mapping
[ ] Step 1.3: Create API Endpoint for Available Transitions
[ ] Step 1.4: Add Transition Metadata to Case Detail API
[ ] Step 1.5: Create State Transition Validation Endpoint

PHASE 2: Enhanced Status Badges
[ ] Step 2.1: Create CSS Classes for Status Badges
[ ] Step 2.2: Create Status Badge HTML Template
[ ] Step 2.3: Update Case List to Use New Badges
[ ] Step 2.4: Update Case Detail to Use New Badges

PHASE 3: State Transition UI Component
[ ] Step 3.1: Create Action Buttons Template
[ ] Step 3.2: Create JavaScript State Action Handler
[ ] Step 3.3: Add State Transition API Call
[ ] Step 3.4: Update Case Detail Page with Action Buttons

PHASE 4: Visual Flow Diagram
[ ] Step 4.1: Choose Visualization Library
[ ] Step 4.2: Create Mermaid Flow Diagram Template
[ ] Step 4.3: Add Substatus Flow Sub-Diagram
[ ] Step 4.4: Make Diagram Interactive
[ ] Step 4.5: Add Diagram to Case Detail Page

PHASE 5: History Timeline Component
[ ] Step 5.1: Create Timeline Component Template
[ ] Step 5.2: Create Timeline CSS Styles
[ ] Step 5.3: Add State History API Endpoint
[ ] Step 5.4: Add Timeline to Case Detail Page
[ ] Step 5.5: Add Duration Formatting Helper

PHASE 6: Testing & Documentation
[ ] Step 6.1: Component Testing
[ ] Step 6.2: Create User Guide
[ ] Step 6.3: Update Main Documentation
[ ] Step 6.4: Create Video Demo (Optional)
```

---

## 🚀 Getting Started

**When ready to implement:**

1. **Read the plan carefully** - Understand all phases
2. **Set up feature branch** - `git checkout -b feature/state-flow-visualization`
3. **Start with Phase 1** - Backend first, UI later
4. **Test each step** - Don't move forward until current step works
5. **Commit frequently** - Small commits for each step
6. **Review after each phase** - Make sure it works before next phase

**Estimated Timeline:**
- Day 1: Phase 1 + Phase 2 (Backend + Basic UI)
- Day 2: Phase 3 + Phase 4 (Interactive Components)
- Day 3: Phase 5 + Phase 6 (Timeline + Testing)

---

## 📞 Questions & Clarifications

Before starting implementation, clarify:

1. **Design preferences** - Any specific color scheme or icons?
2. **Visualization library** - Mermaid.js ok or prefer D3/Cytoscape?
3. **Responsive requirements** - Mobile support needed?
4. **Browser support** - Which browsers to support?
5. **Performance** - Max number of timeline entries to show?

---

**✅ PLAN COMPLETE - Ready for Review**

**Do NOT start implementing until:**
- [ ] Plan reviewed and approved
- [ ] Questions answered
- [ ] Feature branch created
- [ ] All team members notified

---

**Next Steps:**
1. Review this plan
2. Ask questions or request changes
3. Get approval to proceed
4. Start implementation with Phase 1, Step 1.1
