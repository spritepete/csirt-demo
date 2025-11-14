# CSIRT Ticketing System - Developer Quick Reference

**Last Updated:** 2025-10-29

---

## 🎯 Core Concepts (30 Second Overview)

```
Email → Parse → [Has Ticket ID?] → Update Existing : Create New
         ↓
Ticket States: NEW → OPEN → RESOLVED (can reopen)
         ↓
Substatus: AWAITING_REPORTER ↔ AWAITING_ANALYST
         ↓
Colors: 🟢 Green (<24h) | 🟡 Yellow (≥24h) | 🔴 Red (needs analyst)
```

---

## 📊 State Transition Rules

| From State | Action | To State | Conditions |
|------------|--------|----------|------------|
| NEW | Take | OPEN | `owner == null` |
| OPEN | Steal | OPEN | `owner != null`, change owner |
| OPEN | Close | RESOLVED | `owner != null` |
| OPEN | Reject | HIDDEN | Always allowed, comment required |
| RESOLVED | Reporter Reply | OPEN | Auto-reopen with `AWAITING_ANALYST` |

---

## 🎨 Substatus & Color Matrix

| Substatus | Trigger | Color After | Color After 24h | Priority |
|-----------|---------|-------------|-----------------|----------|
| None | Initial state | ⚪ Default | ⚪ Default | Normal |
| AWAITING_REPORTER | Analyst sends response | 🟢 Green | 🟡 Yellow | Medium |
| AWAITING_ANALYST | Reporter replies | 🔴 Red | 🔴 Red | **HIGH** |

---

## 🔧 Key Functions Signature

```python
# Ticket Creation
def create_ticket(reporter_email: str, subject: str, content: str) -> Ticket

# Analyst Actions
def take_ticket(ticket_id: str, analyst_id: str) -> Result
def steal_ticket(ticket_id: str, new_analyst_id: str) -> Result
def close_ticket(ticket_id: str, analyst_id: str, comment: str) -> Result
def reject_ticket(ticket_id: str, analyst_id: str, comment: str, send_reply: bool) -> Result

# Communication
def send_response_to_reporter(ticket_id: str, analyst_id: str, message: str) -> Result
def process_incoming_email(from_email: str, subject: str, content: str) -> Result

# Bulk Operations
def bulk_response(ticket_ids: List[str], message: str, analyst_id: str, 
                  include_resolved: bool = False) -> BulkResult

# UI Helpers
def get_substatus_color(ticket: Ticket) -> str  # Returns: "GREEN"|"YELLOW"|"RED"|"DEFAULT"
```

---

## 🗄️ Database Schema (Essential Fields)

```sql
CREATE TABLE tickets (
    ticket_id VARCHAR(20) PRIMARY KEY,
    state VARCHAR(10) NOT NULL,
    substatus VARCHAR(20),
    owner VARCHAR(100),
    reporter_email VARCHAR(255) NOT NULL,
    subject TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    resolved_at TIMESTAMP,
    substatus_changed_at TIMESTAMP,
    is_hidden BOOLEAN DEFAULT FALSE,
    rejection_comment TEXT,
    resolution_comment TEXT
);
```

---

## 🌐 API Quick Reference

### Main Endpoints
```bash
GET /api/v1/tickets?state=OPEN&substatus=AWAITING_ANALYST
POST /api/v1/tickets/{id}/take
POST /api/v1/tickets/{id}/steal
POST /api/v1/tickets/{id}/close
POST /api/v1/tickets/{id}/reject
POST /api/v1/tickets/{id}/respond
```

---

See **TICKET_SYSTEM_FLOW_DIAGRAM.md** for complete technical details.
