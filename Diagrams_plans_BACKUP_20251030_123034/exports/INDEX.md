# CSIRT Ticketing System - Complete Diagram Index

**Generated:** 2025-10-29  
**Total Diagrams:** 12  
**Formats:** PNG, SVG, HTML, Mermaid (.mmd)

---

## 📊 Diagram Catalog

### 1. Main State Machine
**Files:** `1_main_state_machine.{png,svg,mmd}`  
**Type:** State Diagram  
**Purpose:** Complete ticket lifecycle and state transitions

**Shows:**
- NEW → OPEN → RESOLVED state flow
- Auto-reopen logic (RESOLVED → OPEN on reporter reply)
- HIDDEN state for soft-deleted tickets
- State-specific attributes (owner, substatus, timestamps)

**Use for:** Understanding overall system behavior, architecture review

---

### 2. Email Processing Flow
**Files:** `2_email_processing_flow.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Email routing and ticket creation/update logic

**Shows:**
- Ticket ID extraction from subject line
- Create vs. Update decision tree
- Auto-reopen on RESOLVED tickets
- Database operations and notifications

**Use for:** Email integration implementation, routing logic

---

### 3.1 TAKE Action (Claim Ticket)
**Files:** `3.1_take_action.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Analyst claims NEW ticket workflow

**Shows:**
- State validation (must be NEW)
- Owner validation (must be null)
- Transition to OPEN state
- Audit logging and UI updates

**Use for:** Implementing ticket assignment, validation logic

---

### 3.2 STEAL Action (Transfer Ownership)
**Files:** `3.2_steal_action.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Transfer ticket between analysts

**Shows:**
- State validation (must be OPEN)
- Owner checks (must be different analyst)
- Ownership transfer logic
- Optional notification to previous owner

**Use for:** Implementing ownership transfer, collaborative workflows

---

### 3.3 REJECT/DISCARD Action
**Files:** `3.3_reject_action.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Soft delete tickets with mandatory comment

**Shows:**
- Comment validation (mandatory)
- Optional email to reporter
- Soft delete (is_hidden flag)
- Removal from active views

**Use for:** Implementing ticket rejection, spam handling

---

### 3.4 CLOSE Action (Resolve Ticket)
**Files:** `3.4_close_action.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Mark ticket as resolved

**Shows:**
- State validation (must be OPEN)
- Owner validation (optional check)
- Substatus clearing
- Metrics update (SLA, performance)

**Use for:** Implementing ticket resolution, metrics tracking

---

### 4.1 Analyst Sends Response
**Files:** `4.1_analyst_sends_response.{png,svg,mmd,html}`  
**Type:** Flowchart  
**Purpose:** Analyst replies to ticket reporter

**Shows:**
- Email composition and SMTP sending
- Substatus update to AWAITING_REPORTER
- 24-hour timer start (Green → Yellow)
- Thread management

**Use for:** Implementing response workflow, color logic trigger

---

### 4.2 Bulk Response Action
**Files:** `4.2_bulk_response_action.{png,svg,mmd,html}`  
**Type:** Flowchart  
**Purpose:** Send same response to multiple tickets

**Shows:**
- Ticket selection and validation
- State-based filtering (OPEN, optional RESOLVED)
- Loop processing with success/failure tracking
- Result aggregation

**Use for:** Implementing bulk operations, batch processing

---

### 5.1 Color Determination Algorithm
**Files:** `5.1_color_determination.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Calculate substatus color for UI display

**Shows:**
- 🔴 RED: AWAITING_ANALYST (always)
- 🟢 GREEN: AWAITING_REPORTER < 24h
- 🟡 YELLOW: AWAITING_REPORTER ≥ 24h
- Time-based calculation logic

**Use for:** Implementing UI color coding, visual prioritization

---

### 5.2 Timer Update Logic
**Files:** `5.2_timer_update_logic.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Background job for 24h threshold monitoring

**Shows:**
- Scheduled job (every 5 minutes)
- Ticket age calculation
- Flag setting for overdue tickets (24h+)
- Escalation logic (48h+)

**Use for:** Implementing background jobs, SLA monitoring

---

### 6.1 Dashboard View Queries
**Files:** `6.1_dashboard_queries.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** SQL queries for different queue views

**Shows:**
- 🔵 NEW Queue (unassigned)
- 🟢 My Tickets (analyst's OPEN tickets)
- 🔴 Urgent Queue (AWAITING_ANALYST)
- 🟡 Overdue Queue (AWAITING_REPORTER >24h)
- ✅ Resolved tickets
- 🗑️ Hidden/Rejected

**Use for:** Implementing dashboard views, queue filtering

---

### 6.2 Search Implementation
**Files:** `6.2_search_implementation.{png,svg,mmd}`  
**Type:** Flowchart  
**Purpose:** Ticket search and filtering logic

**Shows:**
- Query parsing (keywords, filters, date ranges)
- SQL query building
- Filter application (state, owner, substatus)
- Pagination and result formatting

**Use for:** Implementing search functionality, filter UI

---

### 7.1 Database Transaction Flow
**Files:** `7.1_db_transaction.{png,svg,mmd}`  
**Type:** Sequence Diagram  
**Purpose:** Critical state change with transaction safety

**Shows:**
- BEGIN TRANSACTION with row locking (FOR UPDATE)
- State validation
- Database updates (tickets, audit_log)
- COMMIT operation
- Cache invalidation and notifications

**Use for:** Implementing transaction safety, concurrency handling

---

### 7.2 Email Processing Transaction
**Files:** `7.2_email_transaction.{png,svg,mmd}`  
**Type:** Sequence Diagram  
**Purpose:** Email-to-ticket routing with transactions

**Shows:**
- Email parsing (headers, body, attachments)
- Ticket ID extraction
- Create vs. Update transaction paths
- Auto-reopen logic for RESOLVED tickets
- Background worker event processing

**Use for:** Implementing email integration, event processing

---

## 📂 File Organization

```
exports/
├── 1_main_state_machine.{png,svg,mmd}
├── 2_email_processing_flow.{png,svg,mmd}
├── 3.1_take_action.{png,svg,mmd}
├── 3.2_steal_action.{png,svg,mmd}
├── 3.3_reject_action.{png,svg,mmd}
├── 3.4_close_action.{png,svg,mmd}
├── 4.1_analyst_sends_response.{png,svg,mmd,html}
├── 4.2_bulk_response_action.{png,svg,mmd,html}
├── 5.1_color_determination.{png,svg,mmd}
├── 5.2_timer_update_logic.{png,svg,mmd}
├── 6.1_dashboard_queries.{png,svg,mmd}
├── 6.2_search_implementation.{png,svg,mmd}
├── 7.1_db_transaction.{png,svg,mmd}
├── 7.2_email_transaction.{png,svg,mmd}
├── batch_export.sh
├── INDEX.md (this file)
└── README.md
```

---

## 🎯 Quick Reference by Use Case

### **Architecture Review**
- Diagram 1: Main State Machine
- Diagram 2: Email Processing Flow
- Diagram 7.1: Database Transaction Flow

### **Implementation Planning**
- All diagrams 3.x: Analyst Actions
- All diagrams 4.x: Communication Flow
- Diagrams 5.x: Color Logic

### **Feature Development**
- Diagram 3.x: For specific analyst actions
- Diagram 6.x: For dashboard and search
- Diagram 5.x: For UI color coding

### **DevOps/Operations**
- Diagram 5.2: Background job scheduling
- Diagram 7.x: Transaction and event processing
- Diagram 6.1: Database query optimization

---

## 🎨 Visual Legend

### **Color Coding in Diagrams**
- 🟢 **Green** (#66bb6a, #c8e6c9, #a5d6a7): Success states, AWAITING_REPORTER <24h
- 🟡 **Yellow** (#fdd835, #fff9c4): Warnings, AWAITING_REPORTER ≥24h, ownership transfer
- 🔴 **Red** (#ef5350, #ffcdd2): Errors, urgent states, AWAITING_ANALYST
- 🔵 **Blue** (#e3f2fd): NEW state, initial operations
- ⚪ **Cyan** (#81c784): Response sending operations
- 🟣 **Light Purple** (#f0f4c3): RESOLVED state

### **Shape Meanings**
- 🔵 **Rounded Rectangle** `(...)`: Start/End nodes
- ⬜ **Rectangle** `[...]`: Process/Action nodes
- 💎 **Diamond** `{...}`: Decision points
- 🗄️ **Cylinder** `[(...)`: Database operations

---

## 📊 Statistics

| Category | Count | Formats |
|----------|-------|---------|
| State Diagrams | 1 | PNG, SVG, MMD |
| Flowcharts | 10 | PNG, SVG, MMD (+ 2 with HTML) |
| Sequence Diagrams | 2 | PNG, SVG, MMD |
| **Total Diagrams** | **12** | **36 PNG, 36 SVG, 12 MMD, 2 HTML** |

---

## 🛠️ Regeneration

To regenerate all diagrams:

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports
./batch_export.sh
```

To regenerate individual diagram:

```bash
mmdc -i 1_main_state_machine.mmd -o 1_main_state_machine.png -b transparent
mmdc -i 1_main_state_machine.mmd -o 1_main_state_machine.svg
```

---

## 📚 Related Documentation

- **Main Technical Spec**: `../TICKET_SYSTEM_FLOW_DIAGRAM.md`
- **Quick Reference**: `../QUICK_REFERENCE.md`
- **Project README**: `../README.md`

---

**Last Updated:** 2025-10-29  
**Version:** 1.0  
**Status:** Complete - All 12 diagrams exported successfully
