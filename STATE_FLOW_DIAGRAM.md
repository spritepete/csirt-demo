# CIM Case State & Status Flow Diagram
**Version:** 1.7.9+  
**Date:** November 12, 2025  
**Scope:** CIM Application Only

> 📚 **NEW: Complete Platform Documentation Available**
> - 🌐 **Full Ecosystem**: `STATE_FLOW_DIAGRAM_COMPLETE.md` - All three apps (CIM + INC + INV)
> - 👁️ **Visual Comparison**: `STATE_FLOW_VISUAL_COMPARISON.md` - Side-by-side flows & integration
> - 📖 **This Document**: CIM-specific details and implementation

---

## 📊 Complete State Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      CIM CASE LIFECYCLE                          │
└─────────────────────────────────────────────────────────────────┘

                         ┌──────────┐
                         │   NEW    │ ← Case created (email arrives)
                         └────┬─────┘
                              │
                ┌─────────────┼─────────────┐
                │             │             │
           [Take]        [Reject]      [Hide]
                │             │             │
                ▼             ▼             ▼
         ┌──────────┐   ┌──────────┐  ┌──────────┐
         │   OPEN   │   │  HIDDEN  │  │  HIDDEN  │
         │          │   └──────────┘  └──────────┘
         │ ┌──────┐ │        │              │
         │ │SUB-  │ │   (rejected)    (spam/false)
         │ │STATUS│ │        │              │
         │ └──────┘ │        ▼              ▼
         └────┬─────┘   [NO RETURN]   [NO RETURN]
              │
              │   ┌─────────────────────────────────┐
              │   │  SUBSTATUS TRANSITIONS (OPEN)   │
              │   │                                  │
              │   │  ┌────────────────┐             │
              │   │  │  in_progress   │ ← Default   │
              │   │  └───┬────────┬───┘             │
              │   │      │        │                  │
              │   │  [Email] [Request Info]          │
              │   │      │        │                  │
              │   │      ▼        ▼                  │
              │   │  ┌─────────────────────────┐    │
              │   │  │  awaiting_reporter      │    │
              │   │  └───────┬─────────────────┘    │
              │   │          │                       │
              │   │     [Reply Email]                │
              │   │          │                       │
              │   │          ▼                       │
              │   │  ┌──────────────────────┐       │
              │   │  │  awaiting_analyst    │       │
              │   │  └───────┬──────────────┘       │
              │   │          │                       │
              │   │   [Analyst Reviews]              │
              │   │          │                       │
              │   │          ▼                       │
              │   │  ┌────────────────┐             │
              │   │  │  in_progress   │             │
              │   │  └────────────────┘             │
              │   │                                  │
              │   └─────────────────────────────────┘
              │
              │  [Resolve] [Close]
              │      │
              ▼      ▼
         ┌──────────┐
         │ RESOLVED │ ← Issue fixed/addressed
         └────┬─────┘
              │
              │   ┌─────────────────┐
              │   │  Special Cases   │
              │   ├─────────────────┤
              │   │ • Linked to INC │
              │   │   Status: OPEN  │
              │   │   Sub: progress │
              │   │                 │
              │   │ • Email reply   │
              │   │   → Auto-reopen│
              │   │   from RESOLVED│
              │   └─────────────────┘
              │
         [Close] [Reopen]
              │      │
              ▼      │
         ┌──────────┐│
         │  CLOSED  ││ ← Archived, final
         └──────────┘│
              │      │
              ▼      │
         [NO RETURN]─┘
```

---

## 🎯 State Definitions

### Primary States

| State | Description | Can Transition To | Notes |
|-------|-------------|-------------------|-------|
| **NEW** | Initial state when case created | OPEN, HIDDEN | Waiting for analyst to take |
| **OPEN** | Case being actively worked | RESOLVED, HIDDEN | Has substatus system |
| **RESOLVED** | Issue addressed, awaiting confirmation | OPEN, CLOSED | Can be reopened by email |
| **CLOSED** | Case archived and finalized | - | Terminal state |
| **HIDDEN** | Rejected/spam/false positive | - | Terminal state |

### Substatus Values (OPEN state only)

| Substatus | Description | Can Transition To | Typical Trigger |
|-----------|-------------|-------------------|-----------------|
| **in_progress** | Analyst actively working | awaiting_reporter, awaiting_analyst | Case taken, work resumed |
| **awaiting_reporter** | Waiting for user response | awaiting_analyst, in_progress | Email sent to reporter |
| **awaiting_analyst** | Reporter replied, needs review | in_progress, awaiting_reporter | Email received from reporter |
| **(none)** | No substatus (NEW/RESOLVED/CLOSED) | in_progress (when opening) | Initial or final states |

---

## 🔄 State Transition Triggers

### 1. Manual Transitions (User Actions)

| Action | From State | To State | Substatus Change | Actor |
|--------|-----------|----------|------------------|-------|
| **Take Case** | NEW | OPEN | → in_progress | Analyst |
| **Send Reply** | OPEN | OPEN | → awaiting_reporter | Analyst |
| **Resolve** | OPEN | RESOLVED | Clear (→ None) | Analyst |
| **Close** | RESOLVED | CLOSED | N/A | Analyst |
| **Reject** | NEW/OPEN | HIDDEN | Clear (→ None) | Analyst |
| **Escalate to INC** | NEW/OPEN | OPEN | → in_progress | Analyst |

### 2. Automatic Transitions (System Actions)

| Event | From State | To State | Substatus Change | Trigger |
|-------|-----------|----------|------------------|---------|
| **Email Received** | OPEN | OPEN | → awaiting_analyst | Inbound email |
| **Email Received** | RESOLVED | OPEN | → awaiting_analyst | Auto-reopen |
| **INC Resolved** | OPEN (linked) | RESOLVED | Clear (→ None) | Parent incident |
| **Bulk Reply** | NEW | OPEN | → awaiting_reporter | INC bulk action |

### 3. Special Cases

| Scenario | Behavior | Notes |
|----------|----------|-------|
| **Case with linked_inc** | Status: OPEN, Substatus: in_progress | Link tracked via linked_inc field |
| **Reporter emails closed case** | Stay CLOSED | Do not auto-reopen from CLOSED |
| **Multiple emails** | Substatus updates each time | in_progress → awaiting_reporter → awaiting_analyst |

---

## 📋 State Validation Rules

### Allowed State Transitions

```python
ALLOWED_STATE_TRANSITIONS = {
    'new': ['open', 'hidden'],           # Can take or reject
    'open': ['resolved', 'hidden'],      # Can resolve or reject
    'resolved': ['open', 'closed'],      # Can reopen or close
    'closed': [],                        # Terminal - no transitions
    'hidden': []                         # Terminal - no transitions
}
```

### Allowed Substatus Transitions (OPEN only)

```python
ALLOWED_SUBSTATUS_TRANSITIONS = {
    None: ['in_progress'],                                    # Start working
    'in_progress': ['awaiting_reporter', 'awaiting_analyst'], # Send email or get reply
    'awaiting_reporter': ['awaiting_analyst', 'in_progress'], # Reply or resume work
    'awaiting_analyst': ['in_progress', 'awaiting_reporter']  # Review or follow up
}
```

### Validation Logic

1. **State transitions** must follow allowed paths
2. **Substatus** only valid when state = 'open'
3. **Substatus cleared** automatically when:
   - State changes from OPEN
   - Case resolved
   - Case closed
   - Case hidden/rejected
4. **Auto-reopen rules:**
   - RESOLVED + email → OPEN/awaiting_analyst ✅
   - CLOSED + email → Stay CLOSED (manual reopen needed) ✅
   - HIDDEN + email → Stay HIDDEN (no reopen) ✅

---

## 🎨 UI Status Badges

### Status Colors

| State | Badge | Color | Icon |
|-------|-------|-------|------|
| NEW | 🆕 NEW | Blue | 📨 |
| OPEN | 🟢 OPEN | Green | 📂 |
| RESOLVED | ✅ RESOLVED | Green checkmark | ✓ |
| CLOSED | ⚫ CLOSED | Gray | 🔒 |
| HIDDEN | 🚫 HIDDEN | Red | ⛔ |

### Substatus Indicators (OPEN state)

| Substatus | Badge | Icon | Meaning |
|-----------|-------|------|---------|
| in_progress | 🔄 Working | ⚙️ | Analyst actively working |
| awaiting_reporter | ⏸️ Waiting | ⏳ | Sent to reporter, waiting response |
| awaiting_analyst | 🔔 Needs Review | 🔔 | Reporter replied, needs attention |

---

## 📊 State History Tracking

Every state/substatus change creates a `CIMStateHistory` record:

```python
CIMStateHistory {
    cim_number: "CIM-2025-04523"
    previous_state: "new"
    new_state: "open"
    previous_substatus: None
    new_substatus: "in_progress"
    changed_by: "analyst1"
    changed_at: "2025-11-12 08:30:00"
    transition_type: "manual"  # manual, automatic, system
    trigger: "take_action"
    reason_comment: "Taking case for investigation"
    duration_in_previous: 3600  # seconds (1 hour in NEW)
}
```

---

## 🔍 Example Flow Scenarios

### Scenario 1: Normal Case Lifecycle
```
1. Email arrives → NEW
2. Analyst takes → OPEN/in_progress
3. Analyst sends reply → OPEN/awaiting_reporter
4. Reporter responds → OPEN/awaiting_analyst
5. Analyst reviews → OPEN/in_progress
6. Issue resolved → RESOLVED
7. Confirmed → CLOSED
```

### Scenario 2: Escalation to Incident
```
1. Email arrives → NEW
2. Analyst takes → OPEN/in_progress
3. Escalate to INC-2025-0894 → OPEN/in_progress (linked_inc set)
4. Work in INC continues → Stay OPEN/in_progress
5. INC resolved → Auto: RESOLVED
6. Confirm closure → CLOSED
```

### Scenario 3: Auto-Reopen on Email
```
1. Case is RESOLVED
2. Reporter sends new email → Auto: OPEN/awaiting_analyst
3. Analyst reviews → OPEN/in_progress
4. More work done...
```

### Scenario 4: Rejection (Spam)
```
1. Email arrives → NEW
2. Analyst reviews → Spam detected
3. Reject with reason → HIDDEN
4. End (terminal state)
```

---

## 🚀 Integration Points

### With INC (Incidents)
- Escalation: Case stays OPEN/in_progress, linked via `linked_inc`
- INC Resolution: Triggers auto-resolve of linked CIM cases
- Bulk Actions: INC can send bulk replies to multiple linked cases

### With Email System
- Inbound: Auto-creates NEW cases or updates OPEN cases to awaiting_analyst
- Outbound: Sets substatus to awaiting_reporter
- Auto-reopen: RESOLVED cases reopen on new email

### With State Manager
- All transitions go through `state_manager.change_case_state()`
- Validation enforced at module level
- History automatically tracked
- Helper functions for common operations

---

**Next Step:** Implementation Plan (see separate document)
