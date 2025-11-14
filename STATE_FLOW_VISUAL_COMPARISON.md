# CSIRT Platform State Flows - Visual Comparison
**Version:** 1.7.9+  
**Date:** November 12, 2025

---

## 📊 Side-by-Side State Comparison

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    CSIRT PLATFORM - THREE APPLICATIONS                        ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌────────────────┐   ┌────────────────┐   ┌────────────────┐              ║
║  │      CIM       │   │      INC       │   │      INV       │              ║
║  │ Case/Event Mgmt│   │   Incident     │   │  Investigation │              ║
║  └────────────────┘   └────────────────┘   └────────────────┘              ║
║                                                                               ║
║  ┌────────────────┐   ┌────────────────┐   ┌────────────────┐              ║
║  │      NEW       │   │      NEW       │   │     DRAFT      │              ║
║  │   📨 Email     │   │  🆕 Created    │   │  📝 Prepared   │              ║
║  └───────┬────────┘   └───────┬────────┘   └───────┬────────┘              ║
║          │                    │                     │                        ║
║   [Take] │ [Reject]    [Take] │            [Send]  │                        ║
║          │     │               │                    │                        ║
║          ▼     ▼               ▼                    ▼                        ║
║  ┌────────────────┐   ┌────────────────┐   ┌────────────────┐              ║
║  │      OPEN      │   │     ACTIVE     │   │      SENT      │              ║
║  │  🟢 Working    │   │  🔵 Assessing  │   │  📧 Awaiting   │              ║
║  │                │   └───────┬────────┘   └───────┬────────┘              ║
║  │  ┌──────────┐  │           │                    │                        ║
║  │  │SUBSTATUS:│  │    [Start Investigation]  [Acknowledged]                ║
║  │  ├──────────┤  │           │                    │                        ║
║  │  │progress  │  │           ▼                    ▼                        ║
║  │  │awaiting_ │  │   ┌────────────────┐   ┌────────────────┐              ║
║  │  │reporter  │  │   │  IN_PROGRESS   │   │ ACKNOWLEDGED   │              ║
║  │  │awaiting_ │  │   │  🔄 Active     │   │  ✅ Confirmed  │              ║
║  │  │analyst   │  │   └───────┬────────┘   └───────┬────────┘              ║
║  │  └──────────┘  │           │                    │                        ║
║  │                │   [Contain Threat]     [Provider Working]                ║
║  └───────┬────────┘           │                    │                        ║
║          │                    ▼                    ▼                        ║
║   [Resolve]            ┌────────────────┐   ┌────────────────┐              ║
║          │             │   CONTAINED    │   │  IN_PROGRESS   │              ║
║          │             │  🛡️ Secured    │   │  ⚙️ Working     │              ║
║          │             └───────┬────────┘   └───────┬────────┘              ║
║          │                    │                    │                        ║
║          ▼                    │ [Resolve]          │ [Complete]             ║
║  ┌────────────────┐           │                    │                        ║
║  │   RESOLVED     │           ▼                    ▼                        ║
║  │   ✅ Fixed     │   ┌────────────────┐   ┌────────────────┐              ║
║  └───────┬────────┘   │    RESOLVED    │   │    RESOLVED    │              ║
║          │            │   ✅ Complete  │   │  ✅ Takedown   │              ║
║   [Close]│            └───────┬────────┘   └────────────────┘              ║
║          │                    │                    │                        ║
║          ▼             [Archive]                   │                        ║
║  ┌────────────────┐           │                    │                        ║
║  │     CLOSED     │           ▼                    ▼                        ║
║  │   ⚫ Archived  │   ┌────────────────┐      [TERMINAL]                    ║
║  └────────────────┘   │     CLOSED     │                                    ║
║          │            │   ⚫ Archived  │                                    ║
║  ┌────────────────┐   └────────────────┘   ┌────────────────┐              ║
║  │     HIDDEN     │           │            │     FAILED     │              ║
║  │  🚫 Rejected   │           │            │   ❌ Unable    │              ║
║  └────────────────┘           ▼            └────────────────┘              ║
║          │               [TERMINAL]                │                        ║
║          ▼                                         ▼                        ║
║     [TERMINAL]                                [TERMINAL]                    ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

## 🔄 Cross-Application Flow Visualization

```
┌─────────────────────────────────────────────────────────────────────┐
│                  EMAIL → CIM → INC → INV WORKFLOW                   │
└─────────────────────────────────────────────────────────────────────┘

📧 Email Arrives
    │
    ▼
┌──────────────┐
│ CIM-04523    │ Status: NEW
│ "Phishing"   │
└──────┬───────┘
       │ [Analyst Takes]
       ▼
┌──────────────┐
│ CIM-04523    │ Status: OPEN/in_progress
│              │
└──────┬───────┘
       │ [Escalate to Incident]
       ▼
┌──────────────┐     ┌──────────────┐
│ CIM-04523    │────▶│ INC-0894     │ Status: NEW
│ OPEN         │     │ "Campaign"   │
│ linked_inc:  │     └──────┬───────┘
│ INC-0894     │            │
└──────────────┘            │ [Commander Assigned]
                            ▼
                     ┌──────────────┐
                     │ INC-0894     │ Status: ACTIVE
                     │              │
                     └──────┬───────┘
                            │ [Investigation Started]
                            ▼
                     ┌──────────────┐
                     │ INC-0894     │ Status: IN_PROGRESS
                     │              │
                     └──────┬───────┘
                            │ [Launch Takedown]
                            ▼
                     ┌──────────────┐     ┌──────────────┐
                     │ INC-0894     │────▶│ INV-0234     │ Status: DRAFT
                     │ IN_PROGRESS  │     │ "Domain TD"  │
                     │              │     └──────┬───────┘
                     │ linked_inv:1 │            │
                     └──────────────┘            │ [Send to Provider]
                                                 ▼
                                          ┌──────────────┐
                                          │ INV-0234     │ Status: SENT
                                          │              │
                                          └──────┬───────┘
                                                 │ [Provider Responds]
                                                 ▼
                                          ┌──────────────┐
                                          │ INV-0234     │ Status: ACKNOWLEDGED
                                          │              │ → IN_PROGRESS
                                          └──────┬───────┘
                                                 │ [Takedown Complete]
                                                 ▼
                                          ┌──────────────┐
                                          │ INV-0234     │ Status: RESOLVED ✅
                                          └──────────────┘
                                                 │
                                    [Updates INC Timeline]
                                                 │
                                                 ▼
                                          ┌──────────────┐
                                          │ INC-0894     │ Status: CONTAINED
                                          │              │
                                          └──────┬───────┘
                                                 │ [Incident Resolved]
                                                 ▼
                                          ┌──────────────┐
                                          │ INC-0894     │ Status: RESOLVED ✅
                                          └──────┬───────┘
                                                 │
                                    [Optional: Auto-resolve CIM]
                                                 │
                                                 ▼
┌──────────────┐
│ CIM-04523    │ Status: RESOLVED ✅
│ linked_inc:  │
│ INC-0894     │
└──────────────┘
```

---

## 📊 State Characteristics Comparison

| Feature | CIM | INC | INV |
|---------|-----|-----|-----|
| **Primary States** | 5 | 6 | 6 |
| **Terminal States** | 2 (CLOSED, HIDDEN) | 1 (CLOSED) | 2 (RESOLVED, FAILED) |
| **Substatus Support** | ✅ Yes (3 types) | ❌ No | ❌ No |
| **Auto-Reopen** | ✅ Yes (email) | ❌ No | ❌ No |
| **Multi-Link** | ❌ No (1:1 INC) | ✅ Yes (many CIM/INV) | ✅ Yes (many INC) |
| **Bulk Operations** | ✅ Yes (via INC) | ✅ Yes (to CIM) | ❌ No |
| **State History** | ✅ Full tracking | ⚠️ Timeline only | ⚠️ Timestamps only |
| **Simple Status** | ❌ No | ✅ Yes (open/resolved) | ❌ No |
| **Email Threading** | ✅ Yes | ❌ No (internal) | ⚠️ Provider comms |

---

## ⚡ State Transition Speed

### Average Transition Times (Estimated)

**CIM:**
- NEW → OPEN: **5 minutes** (analyst response time)
- OPEN → RESOLVED: **2-24 hours** (investigation time)
- RESOLVED → CLOSED: **1-7 days** (confirmation wait)

**INC:**
- NEW → ACTIVE: **15 minutes** (commander assignment)
- ACTIVE → IN_PROGRESS: **30 minutes** (team mobilization)
- IN_PROGRESS → CONTAINED: **4-48 hours** (threat containment)
- CONTAINED → RESOLVED: **2-8 hours** (cleanup & verification)

**INV:**
- DRAFT → SENT: **30 minutes** (report preparation)
- SENT → ACKNOWLEDGED: **2-24 hours** (provider response)
- ACKNOWLEDGED → IN_PROGRESS: **4-72 hours** (provider starts)
- IN_PROGRESS → RESOLVED: **1-14 days** (takedown execution)

---

## 🎯 State Purpose Summary

### CIM States - Case Management Focus
- **NEW**: Triage queue
- **OPEN**: Active case work with substatus tracking
- **RESOLVED**: Fixed, awaiting reporter confirmation
- **CLOSED**: Final archive
- **HIDDEN**: Rejected/spam/false positives

### INC States - Incident Response Focus
- **NEW**: Initial triage
- **ACTIVE**: Assessment & planning
- **IN_PROGRESS**: Active response operations
- **CONTAINED**: Threat neutralized, cleanup underway
- **RESOLVED**: Incident complete
- **CLOSED**: Final documentation & archive

### INV States - External Coordination Focus
- **DRAFT**: Preparing abuse report
- **SENT**: Report sent to provider
- **ACKNOWLEDGED**: Provider confirmed receipt
- **IN_PROGRESS**: Provider working on takedown
- **RESOLVED**: Asset successfully removed
- **FAILED**: Provider unable/unwilling to act

---

## 🔗 Integration State Synchronization

### When CIM Escalates to INC

```
CIM-04523                      INC-0894
─────────                      ────────
Status: NEW/OPEN    ────▶      Status: NEW
Substatus: -                   Simple: open
                    [create]
                    
Status: OPEN        ────▶      Status: ACTIVE
Substatus: in_progress         Simple: open
linked_inc: INC-0894
                    [linked]
                    
Status: OPEN        ────▶      Status: IN_PROGRESS
Substatus: in_progress         Simple: open
                    [tracking]

Status: OPEN        ◀────      Status: RESOLVED
Substatus: in_progress         Simple: resolved
                    [optional auto-resolve]
                    
Status: RESOLVED    ────▶      (no sync)
Substatus: -
                    [independent]
```

### When INC Launches INV

```
INC-0894                       INV-0234
────────                       ────────
Status: IN_PROGRESS ────▶      Status: DRAFT
Simple: open                   
                    [create]
                    
Status: IN_PROGRESS ────▶      Status: SENT
Simple: open                   
                    [sent]
                    
Status: IN_PROGRESS ◀────      Status: ACKNOWLEDGED
Simple: open                   → IN_PROGRESS
                    [timeline update]
                    
Status: CONTAINED   ◀────      Status: RESOLVED
Simple: open                   
                    [timeline update]
```

---

## 📈 State Distribution Analytics

### Typical State Distribution (Healthy System)

**CIM:**
- NEW: 15-20% (incoming queue)
- OPEN: 60-70% (active work)
- RESOLVED: 5-10% (awaiting closure)
- CLOSED: <5% (recent archives)
- HIDDEN: <5% (spam/false)

**INC:**
- NEW: 5-10% (triage queue)
- ACTIVE: 10-15% (assessment)
- IN_PROGRESS: 40-50% (active response)
- CONTAINED: 15-20% (cleanup)
- RESOLVED: 10-15% (recent)
- CLOSED: <5% (recent archives)

**INV:**
- DRAFT: 10-15% (preparing)
- SENT: 20-30% (awaiting ack)
- ACKNOWLEDGED: 5-10% (provider confirms)
- IN_PROGRESS: 30-40% (takedowns)
- RESOLVED: 15-20% (recent)
- FAILED: <5% (provider refusals)

---

## 🚨 Alert Conditions

### CIM Alerts
- **NEW > 24h**: Cases not taken in time
- **OPEN > 7 days**: Long-running cases
- **RESOLVED > 14 days**: Not closed
- **Multiple reopens**: Recurring issues

### INC Alerts
- **NEW > 1h**: Critical not assigned
- **ACTIVE > 4h**: Not progressing
- **IN_PROGRESS > 72h**: Stalled response
- **No linked CIM/INV**: Missing context

### INV Alerts
- **DRAFT > 2h**: Not sent
- **SENT > 48h**: No acknowledgment
- **IN_PROGRESS > 14 days**: Provider delay
- **Multiple failures**: Bad provider

---

## 📚 Related Documentation

- **Complete Flows**: `STATE_FLOW_DIAGRAM_COMPLETE.md`
- **CIM Details**: `STATE_FLOW_DIAGRAM.md`
- **Implementation**: `STATE_FLOW_IMPLEMENTATION_PLAN.md`
- **Quick Reference**: `STATE_FLOW_QUICK_REFERENCE.md`
- **Project Summary**: `STATE_FLOW_PROJECT_SUMMARY.md`
