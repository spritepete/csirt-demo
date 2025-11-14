# Complete CSIRT Platform State Flow Diagram
**Version:** 1.7.9+  
**Date:** November 12, 2025  
**Scope:** CIM + INC + INV Full Ecosystem

---

## 📊 System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│               CSIRT PLATFORM - THREE APPLICATIONS               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    │
│  │     CIM      │───▶│     INC      │───▶│     INV      │    │
│  │  Case/Event  │    │   Incident   │    │ Investigation│    │
│  │  Management  │    │   Response   │    │  & Takedown  │    │
│  └──────────────┘    └──────────────┘    └──────────────┘    │
│         │                   │                    │             │
│         └───────────────────┴────────────────────┘             │
│              Email Threading & Linking System                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Application Purpose & State Summary

| Application | Purpose | Primary States | Final States |
|------------|---------|----------------|--------------|
| **CIM** | Case/Event Management | NEW → OPEN → RESOLVED | CLOSED, HIDDEN |
| **INC** | Incident Coordination | NEW → ACTIVE → IN_PROGRESS → CONTAINED → RESOLVED | CLOSED |
| **INV** | External Investigations | DRAFT → SENT → ACKNOWLEDGED → IN_PROGRESS | RESOLVED, FAILED |

---

## 🔄 CIM (Case/Event Management)

### CIM State Flow

```
                         ┌──────────┐
                         │   NEW    │ ← Email arrives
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
         └────┬─────┘   [TERMINAL]     [TERMINAL]
              │
         [Resolve]
              │
              ▼
         ┌──────────┐
         │ RESOLVED │ ← Issue fixed/addressed
         └────┬─────┘
              │
              │  ┌─────────────────────────┐
              │  │  Auto-reopen on email   │
              │  │  unless CLOSED          │
              │  └─────────────────────────┘
              │
         [Close] [Reopen]
              │      │
              ▼      │
         ┌──────────┐│
         │  CLOSED  ││ ← Final, archived
         └──────────┘│
              │      │
              ▼      │
         [TERMINAL]──┘
```

### CIM Substatus Flow (OPEN state only)

```
┌────────────────────────────────────────────────────────┐
│              CIM SUBSTATUS (OPEN State)                │
├────────────────────────────────────────────────────────┤
│                                                        │
│  ┌────────────────┐                                   │
│  │  in_progress   │ ← Default when taking/working     │
│  └───┬────────┬───┘                                   │
│      │        │                                        │
│  [Email] [Request Info]                               │
│      │        │                                        │
│      ▼        ▼                                        │
│  ┌─────────────────────────┐                          │
│  │  awaiting_reporter      │ ← Sent, waiting response │
│  └───────┬─────────────────┘                          │
│          │                                             │
│     [Reply Email]                                      │
│          │                                             │
│          ▼                                             │
│  ┌──────────────────────┐                             │
│  │  awaiting_analyst    │ ← Reply received, needs     │
│  └───────┬──────────────┘   attention                 │
│          │                                             │
│   [Analyst Reviews]                                    │
│          │                                             │
│          ▼                                             │
│  ┌────────────────┐                                   │
│  │  in_progress   │ ← Back to work                    │
│  └────────────────┘                                   │
│                                                        │
└────────────────────────────────────────────────────────┘
```

### CIM States & Transitions

| State | Description | Can Transition To | Terminal? |
|-------|-------------|-------------------|-----------|
| **NEW** | Email arrived, awaiting analyst | OPEN, HIDDEN | No |
| **OPEN** | Active work (has substatus) | RESOLVED, HIDDEN | No |
| **RESOLVED** | Fixed, awaiting confirmation | OPEN, CLOSED | No |
| **CLOSED** | Archived, final | - | **YES** |
| **HIDDEN** | Rejected/spam/false | - | **YES** |

### CIM Key Features

- **Email Threading**: Auto-reopens RESOLVED cases on new email
- **Substatus System**: Tracks analyst/reporter waiting states
- **INC Escalation**: Case stays OPEN when linked to incident
- **State History**: Full audit trail of all state changes
- **Auto-Complete Events**: All events completed when case resolved

---

## 🚨 INC (Incident Response)

### INC State Flow

```
                         ┌──────────┐
                         │   NEW    │ ← Incident created
                         └────┬─────┘
                              │
                   [Take/Assign/Commander]
                              │
                              ▼
                         ┌──────────┐
                         │  ACTIVE  │ ← Being assessed
                         └────┬─────┘
                              │
                   [Investigation Started]
                              │
                              ▼
                      ┌──────────────┐
                      │ IN_PROGRESS  │ ← Active response
                      └──────┬───────┘
                             │
                   [Threat Contained]
                             │
                             ▼
                      ┌──────────────┐
                      │  CONTAINED   │ ← Threat neutralized
                      └──────┬───────┘
                             │
                   [Incident Resolved]
                             │
                             ▼
                      ┌──────────────┐
                      │   RESOLVED   │ ← Work complete
                      └──────┬───────┘
                             │
                   [Archive & Close]
                             │
                             ▼
                      ┌──────────────┐
                      │    CLOSED    │ ← Final state
                      └──────────────┘
                             │
                             ▼
                        [TERMINAL]
```

### INC Simple Status (v1.7.6+)

```
┌────────────────────────────────────────┐
│      INC SIMPLE STATUS TRACKING        │
├────────────────────────────────────────┤
│                                        │
│  ┌──────────────────┐                 │
│  │   OPEN           │ ← Default       │
│  │                  │                 │
│  │  States:         │                 │
│  │  - new           │                 │
│  │  - active        │                 │
│  │  - in_progress   │                 │
│  │  - contained     │                 │
│  └────────┬─────────┘                 │
│           │                            │
│     [Resolve Incident]                 │
│           │                            │
│           ▼                            │
│  ┌──────────────────┐                 │
│  │   RESOLVED       │ ← Work done     │
│  │                  │                 │
│  │  States:         │                 │
│  │  - resolved      │                 │
│  │  - closed        │                 │
│  └──────────────────┘                 │
│                                        │
└────────────────────────────────────────┘
```

### INC States & Transitions

| State | Simple Status | Description | Can Transition To |
|-------|--------------|-------------|-------------------|
| **NEW** | open | Just created | ACTIVE |
| **ACTIVE** | open | Assessment phase | IN_PROGRESS, RESOLVED |
| **IN_PROGRESS** | open | Active investigation | CONTAINED, RESOLVED |
| **CONTAINED** | open | Threat neutralized | RESOLVED |
| **RESOLVED** | resolved | Work complete | CLOSED |
| **CLOSED** | resolved | Final, archived | **TERMINAL** |

### INC Key Features

- **Multi-Case Linking**: Can link multiple CIM cases
- **Investigation Linking**: Can spawn multiple INV investigations
- **Bulk Operations**: Send replies to all linked cases
- **Timeline**: Complete audit trail of all actions
- **Auto-Resolution**: When resolved, can auto-resolve linked CIM cases
- **Owner Tracking**: Creator (owner) and current modifier (current_owner)

---

## 🔍 INV (Investigation & Takedown)

### INV State Flow

```
                         ┌──────────┐
                         │  DRAFT   │ ← Investigation prepared
                         └────┬─────┘
                              │
                   [Send to Provider]
                              │
                              ▼
                         ┌──────────┐
                         │   SENT   │ ← Abuse report sent
                         └────┬─────┘
                              │
                              │
                ┌─────────────┼─────────────┐
                │             │             │
         [Ack Received] [No Response] [Rejected]
                │             │             │
                ▼             ▼             ▼
         ┌──────────┐   ┌──────────┐  ┌──────────┐
         │ACKNOWLEDGED   │   SENT   │  │  FAILED  │
         └────┬─────┘   │(timeout) │  └──────────┘
              │         └──────┬───┘       │
              │                │            │
    [Provider Working]    [Manual Escalate] │
              │                │            │
              ▼                ▼            ▼
         ┌──────────────┐ ┌────────────┐  [TERMINAL]
         │ IN_PROGRESS  │ │IN_PROGRESS │
         └──────┬───────┘ └──────┬─────┘
                │                │
                │     [Takedown Complete]
                └────────────┬───┘
                             │
                             ▼
                      ┌──────────────┐
                      │   RESOLVED   │ ← Asset taken down
                      └──────┬───────┘
                             │
                     [Verification OK]
                             │
                             ▼
                        [TERMINAL]
```

### INV States & Transitions

| State | Description | Can Transition To | Terminal? |
|-------|-------------|-------------------|-----------|
| **DRAFT** | Being prepared | SENT | No |
| **SENT** | Sent to provider | ACKNOWLEDGED, IN_PROGRESS, FAILED | No |
| **ACKNOWLEDGED** | Provider confirmed receipt | IN_PROGRESS, FAILED | No |
| **IN_PROGRESS** | Provider working on it | RESOLVED, FAILED | No |
| **RESOLVED** | Takedown successful | - | **YES** |
| **FAILED** | Provider refused/unable | - | **YES** |

### INV Key Features

- **Provider Database**: Track abuse contacts & response rates
- **Template System**: Pre-formatted abuse reports
- **Evidence Tracking**: Attach proof (screenshots, logs)
- **Verification**: DNS/HTTP checks to confirm takedown
- **Multi-Incident Link**: One INV can serve multiple INC
- **Time Tracking**: Response time & resolution metrics

---

## 🔗 Cross-Application Workflows

### Workflow 1: Case Escalation (CIM → INC)

```
┌─────────────────────────────────────────────────────────┐
│              CIM TO INC ESCALATION                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  CIM-2025-04523                                         │
│  Status: NEW/OPEN                                       │
│       │                                                 │
│       │ [Analyst: "Escalate to Incident"]             │
│       │                                                 │
│       ▼                                                 │
│  ┌─────────────────────┐                               │
│  │ Create INC-2025-0894│                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            ├─▶ CIM Status: OPEN                        │
│            │   CIM Substatus: in_progress              │
│            │   CIM linked_inc: INC-2025-0894           │
│            │                                            │
│            └─▶ INC Status: NEW                         │
│                INC linked_cim_count: 1                  │
│                INC Timeline: "Escalated from CIM..."   │
│                                                         │
│  ┌─────────────────────┐                               │
│  │ Work continues in   │                               │
│  │ INC, CIM stays OPEN │                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            │ [INC Resolved]                             │
│            │                                            │
│            ▼                                            │
│  ┌─────────────────────┐                               │
│  │ Auto: CIM RESOLVED  │ (optional)                    │
│  │ CIM substatus: None │                               │
│  └─────────────────────┘                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Workflow 2: Investigation Launch (INC → INV)

```
┌─────────────────────────────────────────────────────────┐
│              INC TO INV INVESTIGATION                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  INC-2025-0894                                          │
│  Status: IN_PROGRESS                                    │
│  IOCs: malicious-domain.com                            │
│       │                                                 │
│       │ [Analyst: "Launch Takedown"]                   │
│       │                                                 │
│       ▼                                                 │
│  ┌─────────────────────┐                               │
│  │ Create INV-2025-0234│                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            ├─▶ INV Status: DRAFT                       │
│            │   INV target_asset: malicious-domain.com  │
│            │   INV linked_incidents: [INC-2025-0894]   │
│            │   INV primary_incident: INC-2025-0894     │
│            │                                            │
│            └─▶ INC linked_inv_count: 1                 │
│                INC Timeline: "Investigation launched"  │
│                                                         │
│  ┌─────────────────────┐                               │
│  │ Analyst preps       │                               │
│  │ abuse report        │                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            │ [Send to Provider]                         │
│            │                                            │
│            ▼                                            │
│       INV Status: SENT                                  │
│            │                                            │
│            │ [Provider Responds]                        │
│            │                                            │
│            ▼                                            │
│       INV Status: ACKNOWLEDGED → IN_PROGRESS           │
│            │                                            │
│            │ [Takedown Complete]                        │
│            │                                            │
│            ▼                                            │
│       INV Status: RESOLVED                              │
│       INC Timeline: "Takedown verified"                │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Workflow 3: Bulk Reply (INC → CIM)

```
┌─────────────────────────────────────────────────────────┐
│              INC BULK REPLY TO CIM CASES                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  INC-2025-0894                                          │
│  Linked Cases:                                          │
│    - CIM-2025-04523 (NEW)                              │
│    - CIM-2025-04524 (NEW)                              │
│    - CIM-2025-04525 (OPEN)                             │
│       │                                                 │
│       │ [Analyst: "Bulk Reply to All"]                 │
│       │                                                 │
│       ▼                                                 │
│  ┌─────────────────────┐                               │
│  │ Create bulk_reply_id│                               │
│  │ BULK-2025-1101234   │                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            ├─▶ For each CIM:                           │
│            │   ┌────────────────────────────┐          │
│            │   │ CIM Status: NEW → OPEN     │          │
│            │   │ CIM Substatus: awaiting... │          │
│            │   │                            │          │
│            │   │ Add CIMCorrespondence:     │          │
│            │   │ - direction: outbound      │          │
│            │   │ - bulk_reply_id: BULK-...  │          │
│            │   │ - inc_triggered: true      │          │
│            │   │ - work_status: completed   │          │
│            │   └────────────────────────────┘          │
│            │                                            │
│            └─▶ INC Timeline Entry:                     │
│                - bulk_reply_id: BULK-2025-1101234     │
│                - affected_cases_count: 3               │
│                - entry_type: inc_action                │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Workflow 4: Email Auto-Reopen

```
┌─────────────────────────────────────────────────────────┐
│              EMAIL AUTO-REOPEN LOGIC                    │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Inbound Email Received                                 │
│       │                                                 │
│       ▼                                                 │
│  ┌─────────────────────┐                               │
│  │ Check CIM Status    │                               │
│  └─────────┬───────────┘                               │
│            │                                            │
│            ├─▶ If NEW:                                 │
│            │   └─▶ Create new CIM case                 │
│            │                                            │
│            ├─▶ If OPEN:                                │
│            │   ├─▶ Add to correspondence               │
│            │   └─▶ Set substatus: awaiting_analyst     │
│            │                                            │
│            ├─▶ If RESOLVED:                            │
│            │   ├─▶ Auto-reopen: Status → OPEN         │
│            │   ├─▶ Set substatus: awaiting_analyst     │
│            │   └─▶ Add state history entry             │
│            │                                            │
│            ├─▶ If CLOSED:                              │
│            │   ├─▶ Add to correspondence               │
│            │   └─▶ Status stays CLOSED ⚠️              │
│            │       (Manual reopen required)            │
│            │                                            │
│            └─▶ If HIDDEN:                              │
│                ├─▶ Add to correspondence               │
│                └─▶ Status stays HIDDEN ⚠️              │
│                    (No auto-reopen)                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 State Transition Matrix

### CIM State Transitions

| From → To | NEW | OPEN | RESOLVED | CLOSED | HIDDEN |
|-----------|-----|------|----------|--------|--------|
| **NEW** | - | ✅ Take | ❌ | ❌ | ✅ Reject |
| **OPEN** | ❌ | - | ✅ Resolve | ❌ | ✅ Reject |
| **RESOLVED** | ❌ | ✅ Reopen | - | ✅ Close | ❌ |
| **CLOSED** | ❌ | ❌ | ❌ | - | ❌ |
| **HIDDEN** | ❌ | ❌ | ❌ | ❌ | - |

### INC State Transitions

| From → To | NEW | ACTIVE | IN_PROGRESS | CONTAINED | RESOLVED | CLOSED |
|-----------|-----|--------|-------------|-----------|----------|--------|
| **NEW** | - | ✅ Take | ❌ | ❌ | ❌ | ❌ |
| **ACTIVE** | ❌ | - | ✅ Start | ❌ | ✅ Quick | ❌ |
| **IN_PROGRESS** | ❌ | ❌ | - | ✅ Contain | ✅ Resolve | ❌ |
| **CONTAINED** | ❌ | ❌ | ❌ | - | ✅ Resolve | ❌ |
| **RESOLVED** | ❌ | ❌ | ❌ | ❌ | - | ✅ Archive |
| **CLOSED** | ❌ | ❌ | ❌ | ❌ | ❌ | - |

### INV State Transitions

| From → To | DRAFT | SENT | ACKNOWLEDGED | IN_PROGRESS | RESOLVED | FAILED |
|-----------|-------|------|--------------|-------------|----------|--------|
| **DRAFT** | - | ✅ Send | ❌ | ❌ | ❌ | ❌ |
| **SENT** | ❌ | - | ✅ Ack | ✅ Start | ❌ | ✅ Fail |
| **ACKNOWLEDGED** | ❌ | ❌ | - | ✅ Start | ❌ | ✅ Fail |
| **IN_PROGRESS** | ❌ | ❌ | ❌ | - | ✅ Complete | ✅ Fail |
| **RESOLVED** | ❌ | ❌ | ❌ | ❌ | - | ❌ |
| **FAILED** | ❌ | ❌ | ❌ | ❌ | ❌ | - |

---

## 🔄 Integration Points Summary

### CIM ↔ INC Integration
- **Escalation**: CIM case escalates to INC, stays OPEN with linked_inc field
- **Auto-resolve**: When INC resolved, optionally auto-resolves linked CIM cases
- **Bulk Reply**: INC can send bulk replies to all linked CIM cases
- **Timeline**: INC timeline tracks all CIM correspondence events

### INC ↔ INV Integration
- **Investigation Launch**: INC spawns INV for external coordination
- **Multi-Link**: One INC can have multiple INV investigations
- **Timeline Sync**: INV updates reflect in INC timeline
- **IOC Sharing**: INC provides IOCs to INV for takedown

### Email System Integration
- **Auto-Create**: New emails create NEW CIM cases
- **Auto-Reopen**: Emails to RESOLVED cases reopen them
- **Thread Tracking**: Message-ID and In-Reply-To tracking
- **Bulk Operations**: Support for bulk email actions

---

## 📈 Metrics & Reporting

### State Duration Tracking

Each application tracks time spent in each state via state history:

```python
CIMStateHistory.duration_in_previous  # Seconds in previous state
```

**Key Metrics:**
- Time to Take (NEW → OPEN)
- Time to Resolve (OPEN → RESOLVED)
- Time to Close (RESOLVED → CLOSED)
- Reopens (RESOLVED → OPEN count)

### Cross-Application Metrics

**CIM → INC:**
- Escalation rate (% of CIM escalated to INC)
- Auto-resolve success rate

**INC → INV:**
- Investigation launch rate
- Takedown success rate
- Average resolution time

---

## 🚀 Quick Reference

### State Change Functions

```python
# CIM
from state_manager import change_case_state
change_case_state(cim_number, new_state, new_substatus, ...)

# INC
incident.status = 'resolved'
incident.simple_status = 'resolved'
incident.resolved_at = datetime.utcnow()

# INV
investigation.status = 'resolved'
investigation.resolved_at = datetime.utcnow()
```

### Common State Paths

**Typical CIM:**
```
NEW → OPEN/in_progress → OPEN/awaiting_reporter → 
OPEN/awaiting_analyst → OPEN/in_progress → RESOLVED → CLOSED
```

**Typical INC:**
```
NEW → ACTIVE → IN_PROGRESS → CONTAINED → RESOLVED → CLOSED
```

**Typical INV:**
```
DRAFT → SENT → ACKNOWLEDGED → IN_PROGRESS → RESOLVED
```

---

**Complete Documentation:**
- CIM Details: `STATE_FLOW_DIAGRAM.md`
- Implementation: `STATE_FLOW_IMPLEMENTATION_PLAN.md`
- Quick Reference: `STATE_FLOW_QUICK_REFERENCE.md`
