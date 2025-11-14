# CSIRT Email Ticketing System - Technical Flow Diagrams
**Version:** 1.0  
**Date:** 2025-10-29  
**Author:** Engineering Specification

---

## 🎯 System Overview

This document contains technical flow diagrams for implementing the CSIRT email ticketing system with state management, substatus tracking, and analyst workflow automation.

### Key Concepts
- **States**: NEW → OPEN → RESOLVED (with auto-reopen capability)
- **Substatus**: AWAITING_REPORTER (🟢/🟡) ↔ AWAITING_ANALYST (🔴)
- **Actions**: Take, Steal, Respond, Close, Reject/Discard
- **Color Logic**: Time-based visual indicators for ticket priority

---

## 📊 1. Main State Machine

```mermaid
stateDiagram-v2
    [*] --> NEW: Email Received<br/>(No Ticket ID)
    
    NEW --> OPEN: Take Action<br/>(Assign Owner)
    
    OPEN --> OPEN: Analyst Response<br/>(Substatus: AWAITING_REPORTER)
    OPEN --> OPEN: Reporter Reply<br/>(Substatus: AWAITING_ANALYST)
    OPEN --> OPEN: Steal Action<br/>(Change Owner)
    OPEN --> RESOLVED: Close Action<br/>(Clear Substatus)
    OPEN --> HIDDEN: Reject/Discard<br/>(Soft Delete)
    
    RESOLVED --> OPEN: Reporter Reply<br/>(Auto-Reopen +<br/>AWAITING_ANALYST)
    
    HIDDEN --> [*]: Permanently Delete<br/>(Optional Admin Action)
    RESOLVED --> [*]: Archive<br/>(After Retention Period)
    
    note right of NEW
        Owner: None
        Substatus: None
    end note
    
    note right of OPEN
        Owner: Analyst ID
        Substatus: Optional
        - AWAITING_REPORTER
        - AWAITING_ANALYST
    end note
    
    note right of RESOLVED
        Owner: Last Analyst
        Substatus: None (Cleared)
        Resolved_at: Timestamp
    end note
    
    note right of HIDDEN
        Visible: False
        Rejection_comment: Required
        Original state preserved
    end note
```

---

## 🔄 2. Email Processing Flow

```mermaid
flowchart TD
    Start([Email Received]) --> Parse[Parse Email Headers<br/>- From<br/>- Subject<br/>- Body<br/>- Attachments]
    
    Parse --> ExtractID{Extract Ticket ID<br/>Regex: \\[INC-\\d{4}-\\d{6}\\]}
    
    ExtractID -->|No Match| CreatePath[CREATE NEW PATH]
    ExtractID -->|Match Found| UpdatePath[UPDATE EXISTING PATH]
    
    %% CREATE PATH
    CreatePath --> GenID[Generate Ticket ID<br/>Format: INC-YYYY-NNNNNN]
    GenID --> CreateTicket[Create Ticket Object:<br/>- ticket_id<br/>- state = NEW<br/>- owner = null<br/>- substatus = null<br/>- reporter_email<br/>- created_at = now]
    CreateTicket --> SaveNew[(Save to Database)]
    SaveNew --> QueueNew[Add to NEW Queue]
    QueueNew --> NotifyNew[Notify: New Ticket<br/>Dashboard Update]
    NotifyNew --> EndCreate([End])
    
    %% UPDATE PATH
    UpdatePath --> FindTicket{Lookup Ticket<br/>in Database}
    
    FindTicket -->|Not Found| OrphanID[Log Warning:<br/>Orphaned Ticket ID]
    OrphanID --> CreatePath
    
    FindTicket -->|Found| CheckState{Current State?}
    
    CheckState -->|NEW or OPEN| AppendThread[Append to Thread:<br/>- Message content<br/>- Timestamp<br/>- From: reporter]
    
    CheckState -->|RESOLVED| ReopenTicket[REOPEN TICKET:<br/>- state = OPEN<br/>- substatus = AWAITING_ANALYST<br/>- updated_at = now]
    ReopenTicket --> LogReopen[Log: Ticket Reopened<br/>Reason: Reporter Reply]
    LogReopen --> AppendThread
    
    AppendThread --> SetSubstatus[Set Substatus:<br/>AWAITING_ANALYST<br/>🔴 Red Priority]
    SetSubstatus --> SaveUpdate[(Update Database)]
    SaveUpdate --> NotifyAnalyst[Alert Analyst:<br/>New Response Received]
    NotifyAnalyst --> EndUpdate([End])
    
    style CreateTicket fill:#e3f2fd
    style ReopenTicket fill:#fff9c4
    style SetSubstatus fill:#ef5350,color:#fff
    style NotifyAnalyst fill:#ef5350,color:#fff
```

---

## 👤 3. Analyst Action Workflows

### 3.1 TAKE Action (Claim Ticket)

```mermaid
flowchart TD
    Start([Analyst Clicks TAKE]) --> GetTicket[Fetch Ticket Object<br/>by ticket_id]
    
    GetTicket --> CheckState{Validate State}
    
    CheckState -->|state != NEW| Error1[❌ Return Error:<br/>Ticket not in NEW state]
    Error1 --> End1([End with Error])
    
    CheckState -->|state == NEW| CheckOwner{Validate Owner}
    
    CheckOwner -->|owner != null| Error2[❌ Return Error:<br/>Ticket already has owner]
    Error2 --> End2([End with Error])
    
    CheckOwner -->|owner == null| Assign[Update Ticket:<br/>- owner = analyst_id<br/>- state = OPEN<br/>- updated_at = now]
    
    Assign --> LogAction[Log Audit Trail:<br/>Action: TAKE<br/>By: analyst_id<br/>Timestamp: now]
    
    LogAction --> SaveDB[(Commit to Database)]
    SaveDB --> Notify[Update UI:<br/>- Remove from NEW queue<br/>- Add to My Tickets]
    Notify --> Success([✅ Success])
    
    style Assign fill:#c8e6c9
    style Success fill:#66bb6a,color:#fff
    style Error1 fill:#ffcdd2
    style Error2 fill:#ffcdd2
```

### 3.2 STEAL Action (Transfer Ownership)

```mermaid
flowchart TD
    Start([Analyst Clicks STEAL]) --> GetTicket[Fetch Ticket Object]
    
    GetTicket --> ValidateState{state == OPEN?}
    
    ValidateState -->|No| Error1[❌ Error: Not OPEN]
    Error1 --> End1([End with Error])
    
    ValidateState -->|Yes| ValidateOwner{Has Different Owner?}
    
    ValidateOwner -->|owner == null| Error2[❌ Error: No current owner<br/>Use TAKE instead]
    Error2 --> End2([End with Error])
    
    ValidateOwner -->|owner == analyst_id| Error3[❌ Error: Already yours]
    Error3 --> End3([End with Error])
    
    ValidateOwner -->|owner != analyst_id| StorePrevious[Store previous_owner<br/>= ticket.owner]
    
    StorePrevious --> Transfer[Update Ticket:<br/>- owner = analyst_id<br/>- updated_at = now]
    
    Transfer --> LogSteal[Log Audit Trail:<br/>Action: STEAL<br/>From: previous_owner<br/>To: analyst_id]
    
    LogSteal --> NotifyPrevious[Optional: Notify Previous Owner<br/>Email/Slack: Ticket transferred]
    
    NotifyPrevious --> SaveDB[(Commit to Database)]
    SaveDB --> UpdateUI[Update UI:<br/>- Move to new owner's queue]
    UpdateUI --> Success([✅ Success])
    
    style Transfer fill:#fff9c4
    style Success fill:#66bb6a,color:#fff
```

### 3.3 REJECT/DISCARD Action (Soft Delete)

```mermaid
flowchart TD
    Start([Analyst Clicks REJECT]) --> ShowForm[Display Modal:<br/>- Comment field mandatory<br/>- Checkbox: Send reply to reporter]
    
    ShowForm --> ValidateInput{Comment provided?}
    
    ValidateInput -->|Empty| Error[❌ Error: Comment is mandatory]
    Error --> ShowForm
    
    ValidateInput -->|Provided| CheckReply{Send reply?}
    
    CheckReply -->|Yes| SendEmail[Send Email to Reporter:<br/>Subject: Re: ... &#91;ticket_id&#93;<br/>Body: comment<br/>From: analyst]
    CheckReply -->|No| SkipEmail[Skip email notification]
    
    SendEmail --> MarkHidden[Update Ticket:<br/>- is_hidden = true<br/>- rejection_comment = comment<br/>- rejected_by = analyst_id<br/>- rejected_at = now]
    
    SkipEmail --> MarkHidden
    
    MarkHidden --> LogReject[Log Audit Trail:<br/>Action: REJECT<br/>Comment: comment<br/>Reply sent: yes/no]
    
    LogReject --> SaveDB[(Commit to Database)]
    SaveDB --> RemoveUI[Remove from Active Views:<br/>- NEW queue<br/>- My Tickets<br/>- All queues]
    RemoveUI --> Success([✅ Success: Ticket Hidden])
    
    style MarkHidden fill:#ffcdd2
    style Success fill:#66bb6a,color:#fff
```

### 3.4 CLOSE Action (Resolve Ticket)

```mermaid
flowchart TD
    Start([Analyst Clicks CLOSE]) --> ShowModal[Display Modal:<br/>- Resolution comment field<br/>- Summary/Notes optional]
    
    ShowModal --> GetTicket[Fetch Ticket Object]
    
    GetTicket --> ValidateState{state == OPEN?}
    
    ValidateState -->|No| Error[❌ Error:<br/>Can only close OPEN tickets]
    Error --> End1([End with Error])
    
    ValidateState -->|Yes| ValidateOwner{Optional Check:<br/>owner == analyst_id?}
    
    ValidateOwner -->|No| Error2[❌ Error:<br/>Only owner can close<br/>Use STEAL first]
    Error2 --> End2([End with Error])
    
    ValidateOwner -->|Yes| UpdateTicket[Update Ticket:<br/>- state = RESOLVED<br/>- substatus = null<br/>- resolved_at = now<br/>- resolution_comment<br/>- updated_at = now]
    
    UpdateTicket --> LogClose[Log Audit Trail:<br/>Action: CLOSE<br/>By: analyst_id<br/>Resolution: comment]
    
    LogClose --> SaveDB[(Commit to Database)]
    SaveDB --> RemoveQueue[Remove from Active Queues:<br/>Move to Resolved view]
    RemoveQueue --> UpdateMetrics[Update Metrics:<br/>- Avg resolution time<br/>- Analyst performance<br/>- SLA compliance]
    UpdateMetrics --> Success([✅ Success: Ticket Resolved])
    
    style UpdateTicket fill:#f0f4c3
    style Success fill:#66bb6a,color:#fff
```

---

## 💬 4. Response & Communication Flow

### 4.1 Analyst Sends Response

```mermaid
flowchart TD
    Start([Analyst Composes Response]) --> GetTicket[Fetch Ticket Object]
    
    GetTicket --> ValidateState{state in<br/>&#91;NEW, OPEN&#93;?}
    
    ValidateState -->|No| Error[❌ Error: Invalid state<br/>Cannot respond to RESOLVED/HIDDEN]
    Error --> End1([End with Error])
    
    ValidateState -->|Yes| ComposeEmail[Prepare Email:<br/>To: reporter_email<br/>Subject: Re: subject &#91;ticket_id&#93;<br/>Body: response<br/>From: analyst_email]
    
    ComposeEmail --> SendSMTP[Send via SMTP Gateway]
    
    SendSMTP --> CheckSuccess{Email Sent?}
    
    CheckSuccess -->|Failed| Error2[❌ Error: SMTP failure<br/>Log error, retry logic]
    Error2 --> End2([End with Error])
    
    CheckSuccess -->|Success| AppendThread[Append to Thread:<br/>- From: analyst<br/>- To: reporter<br/>- Content<br/>- Timestamp<br/>- Type: OUTBOUND]
    
    AppendThread --> UpdateSubstatus[Update Ticket:<br/>- substatus = AWAITING_REPORTER<br/>- substatus_changed_at = now<br/>- updated_at = now]
    
    UpdateSubstatus --> StartTimer[Start 24h Timer<br/>For color change:<br/>🟢 Green → 🟡 Yellow]
    
    StartTimer --> LogResponse[Log Audit Trail:<br/>Action: RESPONSE_SENT<br/>By: analyst_id]
    
    LogResponse --> SaveDB[(Commit to Database)]
    SaveDB --> UpdateUI[Update UI:<br/>- Set color: 🟢 Green<br/>- Move to AWAITING_REPORTER section]
    UpdateUI --> Success([✅ Success])
    
    style UpdateSubstatus fill:#a5d6a7
    style StartTimer fill:#a5d6a7
    style Success fill:#66bb6a,color:#fff
```

### 4.2 Bulk Response Action

```mermaid
flowchart TD
    Start([Analyst Selects<br/>Multiple Tickets]) --> ShowModal[Display Bulk Action Modal:<br/>- Message template<br/>- Preview selected tickets<br/>- Checkbox: Include RESOLVED]
    
    ShowModal --> ValidateSelection{Tickets<br/>selected?}
    
    ValidateSelection -->|No| Error[❌ Error: No tickets selected]
    Error --> End1([End])
    
    ValidateSelection -->|Yes| GetInput[Get User Input:<br/>- Message text<br/>- include_resolved flag]
    
    GetInput --> InitCounters[Initialize Counters:<br/>success_count = 0<br/>failed_count = 0<br/>results = &#91;&#93;]
    
    InitCounters --> LoopStart{For Each<br/>Ticket ID}
    
    LoopStart -->|Next| FetchTicket[Fetch Ticket Object]
    
    FetchTicket --> CheckState{State Valid?}
    
    CheckState -->|OPEN| AllowedOpen[✅ Allowed]
    CheckState -->|RESOLVED<br/>+ flag=true| AllowedResolved[✅ Allowed]
    CheckState -->|NEW| SkipNew[❌ Skip: Cannot respond to NEW<br/>Reason: No owner assigned]
    CheckState -->|RESOLVED<br/>+ flag=false| SkipResolved[❌ Skip: RESOLVED excluded<br/>By user preference]
    CheckState -->|HIDDEN| SkipHidden[❌ Skip: Ticket is hidden]
    
    AllowedOpen --> SendResponse[Call send_response_to_reporter<br/>ticket_id, analyst_id, message]
    AllowedResolved --> SendResponse
    
    SendResponse --> CheckResult{Success?}
    
    CheckResult -->|Yes| IncrementSuccess[success_count++<br/>Add to success list]
    CheckResult -->|No| IncrementFailed[failed_count++<br/>Add to failed list with reason]
    
    SkipNew --> IncrementFailed
    SkipResolved --> IncrementFailed
    SkipHidden --> IncrementFailed
    
    IncrementSuccess --> LoopEnd{More<br/>Tickets?}
    IncrementFailed --> LoopEnd
    
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| ShowResults[Display Results:<br/>- Total processed<br/>- Success count<br/>- Failed count<br/>- Detailed list per ticket]
    
    ShowResults --> LogBulk[Log Audit Trail:<br/>Action: BULK_RESPONSE<br/>Success: N<br/>Failed: M]
    
    LogBulk --> End2([Complete])
    
    style SendResponse fill:#81c784
    style IncrementSuccess fill:#66bb6a,color:#fff
    style IncrementFailed fill:#ffcdd2
```

---

## 🎨 5. Substatus Color Logic

### 5.1 Color Determination Algorithm

```mermaid
flowchart TD
    Start([Display Ticket in UI]) --> GetTicket[Fetch Ticket Object]
    
    GetTicket --> HasSubstatus{substatus<br/>!= null?}
    
    HasSubstatus -->|No| DefaultColor[Display Color: ⚪ Default<br/>Grey or White<br/>No special indicator]
    DefaultColor --> End1([Render])
    
    HasSubstatus -->|Yes| CheckType{substatus<br/>type?}
    
    CheckType -->|AWAITING_ANALYST| RedColor[Display Color: 🔴 RED<br/>CSS: background-color: #ef5350<br/>Priority: CRITICAL<br/>Sort: Top of queue]
    
    CheckType -->|AWAITING_REPORTER| CalcTime[Calculate Time Elapsed:<br/>elapsed = now - substatus_changed_at<br/>elapsed_hours = elapsed / 3600]
    
    CalcTime --> CompareTime{elapsed_hours<br/>>= 24?}
    
    CompareTime -->|No| GreenColor[Display Color: 🟢 GREEN<br/>CSS: background-color: #66bb6a<br/>Label: Recent response<br/>Timer: Show countdown]
    
    CompareTime -->|Yes| YellowColor[Display Color: 🟡 YELLOW<br/>CSS: background-color: #fdd835<br/>Label: Overdue response<br/>Warning indicator]
    
    RedColor --> End2([Render])
    GreenColor --> End3([Render])
    YellowColor --> End4([Render])
    
    style RedColor fill:#ef5350,color:#fff
    style GreenColor fill:#66bb6a,color:#fff
    style YellowColor fill:#fdd835
```

### 5.2 Timer Update Logic (Background Job)

```mermaid
flowchart TD
    Start([Scheduled Job: Every 5 min]) --> QueryDB[SELECT * FROM tickets<br/>WHERE substatus = 'AWAITING_REPORTER'<br/>AND is_hidden = false]
    
    QueryDB --> CheckResults{Found<br/>tickets?}
    
    CheckResults -->|No| Sleep[Wait 5 minutes]
    Sleep --> Start
    
    CheckResults -->|Yes| LoopStart{For Each<br/>Ticket}
    
    LoopStart --> CalcTime[Calculate:<br/>elapsed = now - substatus_changed_at<br/>hours = elapsed / 3600]
    
    CalcTime --> CheckThreshold{hours >= 24<br/>AND<br/>not flagged?}
    
    CheckThreshold -->|Yes| SetFlag[Set needs_attention = true<br/>Update UI cache<br/>Trigger alert]
    
    CheckThreshold -->|No| CheckFlag{hours >= 48<br/>AND<br/>not escalated?}
    
    SetFlag --> CheckFlag
    
    CheckFlag -->|Yes| Escalate[Create Alert:<br/>- Notify team lead<br/>- Add to escalation queue<br/>- Mark escalated = true]
    
    CheckFlag -->|No| NextTicket[Move to next ticket]
    Escalate --> NextTicket
    
    NextTicket --> LoopEnd{More<br/>Tickets?}
    
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| UpdateCache[Update UI Cache:<br/>Refresh dashboard counts<br/>Update color indicators]
    
    UpdateCache --> Sleep
    
    style SetFlag fill:#fdd835
    style Escalate fill:#ef5350,color:#fff
```

---

## 🔍 6. Query & Filter Logic

### 6.1 Dashboard View Queries

```mermaid
flowchart LR
    subgraph "Queue Definitions"
        Q1["🔵 NEW Queue<br/>SELECT * FROM tickets<br/>WHERE state = 'NEW'<br/>AND is_hidden = false<br/>ORDER BY created_at ASC"]
        
        Q2["🟢 My Tickets<br/>SELECT * FROM tickets<br/>WHERE state = 'OPEN'<br/>AND owner = current_analyst<br/>AND is_hidden = false<br/>ORDER BY updated_at DESC"]
        
        Q3["🔴 Urgent<br/>SELECT * FROM tickets<br/>WHERE substatus = 'AWAITING_ANALYST'<br/>AND is_hidden = false<br/>ORDER BY substatus_changed_at ASC"]
        
        Q4["🟡 Overdue<br/>SELECT * FROM tickets<br/>WHERE substatus = 'AWAITING_REPORTER'<br/>AND substatus_changed_at < now - INTERVAL '24 hours'<br/>AND is_hidden = false<br/>ORDER BY substatus_changed_at ASC"]
        
        Q5["✅ Resolved<br/>SELECT * FROM tickets<br/>WHERE state = 'RESOLVED'<br/>AND is_hidden = false<br/>ORDER BY resolved_at DESC<br/>LIMIT 100"]
        
        Q6["🗑️ Hidden/Rejected<br/>SELECT * FROM tickets<br/>WHERE is_hidden = true<br/>ORDER BY rejected_at DESC"]
    end
    
    subgraph "Priority Sorting"
        Q3 --> Sort1[Sort Priority:<br/>1. Time waiting longest<br/>2. Original created_at]
        Q4 --> Sort2[Sort Priority:<br/>1. Oldest overdue first<br/>2. Time past 24h threshold]
    end
    
    style Q3 fill:#ef5350,color:#fff
    style Q4 fill:#fdd835
```

### 6.2 Search Implementation

```mermaid
flowchart TD
    Start([User Enters Search]) --> ParseInput[Parse Search Query:<br/>- Keywords<br/>- Filters<br/>- Date range]
    
    ParseInput --> BuildQuery[Build SQL Query:<br/>Base: SELECT * FROM tickets]
    
    BuildQuery --> AddFilters{Apply<br/>Filters}
    
    AddFilters --> F1[State Filter:<br/>WHERE state IN &#91;...&#93;]
    AddFilters --> F2[Owner Filter:<br/>AND owner = '...']
    AddFilters --> F3[Substatus Filter:<br/>AND substatus = '...']
    AddFilters --> F4[Date Range:<br/>AND created_at BETWEEN ... AND ...]
    AddFilters --> F5[Keyword Search:<br/>AND &#40;subject LIKE '%...%'<br/>OR ticket_id LIKE '%...%'<br/>OR reporter_email LIKE '%...%'&#41;]
    
    F1 --> ExecuteQuery
    F2 --> ExecuteQuery
    F3 --> ExecuteQuery
    F4 --> ExecuteQuery
    F5 --> ExecuteQuery[Execute Query]
    
    ExecuteQuery --> CheckResults{Found<br/>Results?}
    
    CheckResults -->|No| Empty[Display: No tickets found<br/>Suggest: Check filters]
    Empty --> End1([End])
    
    CheckResults -->|Yes| ApplyPagination[Apply Pagination:<br/>LIMIT 50 OFFSET N]
    
    ApplyPagination --> FormatResults[Format Results:<br/>- Apply color coding<br/>- Calculate time elapsed<br/>- Add action buttons]
    
    FormatResults --> DisplayTable[Render Results Table:<br/>- Ticket ID<br/>- Subject<br/>- State<br/>- Substatus with color<br/>- Owner<br/>- Age<br/>- Actions]
    
    DisplayTable --> End2([End])
```

---

## 🔐 7. Database Transaction Flow

### 7.1 Critical Transaction: State Change

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as API Controller
    participant Val as Validator
    participant DB as Database
    participant Cache as Redis Cache
    participant Log as Audit Logger
    participant Notify as Notification Service
    
    UI->>API: POST /tickets/{id}/action<br/>{action: "close", comment: "..."}
    
    API->>DB: BEGIN TRANSACTION
    activate DB
    
    API->>DB: SELECT * FROM tickets<br/>WHERE ticket_id = ?<br/>FOR UPDATE
    DB-->>API: Ticket object (locked)
    
    API->>Val: Validate state transition<br/>(OPEN → RESOLVED)
    
    alt Invalid Transition
        Val-->>API: ❌ Error: Invalid state
        API->>DB: ROLLBACK
        deactivate DB
        API-->>UI: 400 Bad Request
    else Valid Transition
        Val-->>API: ✅ Valid
        
        API->>DB: UPDATE tickets SET<br/>state='RESOLVED',<br/>substatus=NULL,<br/>resolved_at=now<br/>WHERE ticket_id = ?
        
        API->>DB: INSERT INTO audit_log<br/>(action, ticket_id, analyst, timestamp)
        
        API->>DB: COMMIT
        deactivate DB
        
        API->>Cache: INVALIDATE ticket:{id}
        API->>Cache: UPDATE queue:resolved
        
        API->>Log: Log action details
        
        API->>Notify: Send notification<br/>(Optional: Reporter email)
        
        API-->>UI: 200 OK<br/>{success: true, ticket: {...}}
    end
```

### 7.2 Email Processing Transaction

```mermaid
sequenceDiagram
    participant MTA as Mail Server
    participant Parser as Email Parser
    participant Router as Ticket Router
    participant DB as Database
    participant Queue as Message Queue
    participant Worker as Background Worker
    
    MTA->>Parser: New email received
    Parser->>Parser: Extract headers<br/>Parse body<br/>Extract attachments
    
    Parser->>Router: Route email<br/>{from, subject, body, attachments}
    
    Router->>Router: Extract ticket ID<br/>Regex: [INC-YYYY-NNNNNN]
    
    alt New Ticket (No ID)
        Router->>DB: BEGIN TRANSACTION
        activate DB
        Router->>DB: INSERT INTO tickets<br/>(ticket_id, state='NEW', ...)
        Router->>DB: INSERT INTO ticket_messages<br/>(ticket_id, content, ...)
        Router->>DB: COMMIT
        deactivate DB
        Router->>Queue: Publish: new_ticket_created
    else Existing Ticket (ID Found)
        Router->>DB: BEGIN TRANSACTION
        activate DB
        Router->>DB: SELECT * FROM tickets<br/>WHERE ticket_id = ?<br/>FOR UPDATE
        DB-->>Router: Ticket object
        
        alt Ticket is RESOLVED
            Router->>DB: UPDATE tickets SET<br/>state='OPEN',<br/>substatus='AWAITING_ANALYST'
        else Ticket is NEW/OPEN
            Router->>DB: UPDATE tickets SET<br/>substatus='AWAITING_ANALYST',<br/>substatus_changed_at=now
        end
        
        Router->>DB: INSERT INTO ticket_messages<br/>(ticket_id, from, content, timestamp)
        Router->>DB: COMMIT
        deactivate DB
        Router->>Queue: Publish: ticket_updated
    end
    
    Queue->>Worker: Process event
    Worker->>Worker: Update search index<br/>Trigger notifications<br/>Update metrics
```

---

## 📋 8. API Endpoints Specification

### REST API Design

```
BASE_URL: /api/v1/tickets

# Ticket CRUD
GET    /tickets                    # List tickets (with filters)
GET    /tickets/{id}              # Get single ticket
POST   /tickets                    # Create ticket (manual)
PATCH  /tickets/{id}              # Update ticket fields
DELETE /tickets/{id}              # Soft delete (set is_hidden=true)

# Ticket Actions
POST   /tickets/{id}/take         # Claim ticket (NEW → OPEN)
POST   /tickets/{id}/steal        # Transfer ownership
POST   /tickets/{id}/reject       # Reject/Discard with comment
POST   /tickets/{id}/close        # Resolve ticket (OPEN → RESOLVED)
POST   /tickets/{id}/respond      # Send response to reporter

# Bulk Actions
POST   /tickets/bulk/respond      # Bulk response action
POST   /tickets/bulk/assign       # Bulk assign to analyst
POST   /tickets/bulk/close        # Bulk close multiple tickets

# Thread & Messages
GET    /tickets/{id}/thread       # Get full conversation thread
POST   /tickets/{id}/notes        # Add internal note (not sent to reporter)

# Queue Views
GET    /tickets/queues/new        # Get NEW queue
GET    /tickets/queues/my         # Get current analyst's tickets
GET    /tickets/queues/urgent     # Get AWAITING_ANALYST tickets
GET    /tickets/queues/overdue    # Get overdue AWAITING_REPORTER

# Analytics
GET    /tickets/stats             # Dashboard statistics
GET    /tickets/metrics/analyst   # Per-analyst metrics
```

### Example Request/Response

```json
// POST /tickets/{id}/close
{
  "resolution_comment": "Issue resolved by restarting service",
  "notify_reporter": true,
  "tags": ["network", "resolved"]
}

// Response 200 OK
{
  "success": true,
  "ticket": {
    "ticket_id": "INC-2025-000123",
    "state": "RESOLVED",
    "substatus": null,
    "resolved_at": "2025-10-29T15:30:00Z",
    "resolved_by": "analyst@example.com",
    "resolution_comment": "Issue resolved by restarting service"
  },
  "metrics": {
    "time_to_resolution_hours": 2.5,
    "response_count": 3,
    "sla_met": true
  }
}
```

---

## 🎯 9. Implementation Checklist

### Phase 1: Core Engine (Week 1-2)
- [ ] Database schema creation
  - [ ] `tickets` table with indexes
  - [ ] `ticket_messages` table
  - [ ] `ticket_audit_log` table
- [ ] Email integration
  - [ ] IMAP listener for incoming emails
  - [ ] SMTP sender for outgoing responses
  - [ ] Ticket ID extraction regex
- [ ] State machine implementation
  - [ ] NEW → OPEN transition
  - [ ] OPEN → RESOLVED transition
  - [ ] Auto-reopen on RESOLVED reply
- [ ] Basic CRUD API endpoints

### Phase 2: Analyst Actions (Week 3)
- [ ] Take action (NEW → OPEN with owner)
- [ ] Steal action (ownership transfer)
- [ ] Close action (OPEN → RESOLVED)
- [ ] Reject/Discard action (soft delete)
- [ ] Response sending with substatus update

### Phase 3: Substatus & Color Logic (Week 4)
- [ ] Substatus state management
  - [ ] AWAITING_REPORTER on analyst response
  - [ ] AWAITING_ANALYST on reporter reply
- [ ] Color calculation logic
  - [ ] Green (< 24h)
  - [ ] Yellow (≥ 24h)
  - [ ] Red (AWAITING_ANALYST)
- [ ] Background job for 24h threshold monitoring

### Phase 4: UI & Dashboard (Week 5)
- [ ] Queue views implementation
  - [ ] NEW queue
  - [ ] My Tickets
  - [ ] Urgent (Red)
  - [ ] Overdue (Yellow)
  - [ ] Resolved
- [ ] Color-coded ticket cards
- [ ] Action buttons on tickets
- [ ] Search and filter interface

### Phase 5: Advanced Features (Week 6+)
- [ ] Bulk actions
- [ ] Internal notes
- [ ] Attachment handling
- [ ] Template responses
- [ ] SLA tracking
- [ ] Metrics dashboard
- [ ] Notification system (Slack/Email)

---

## 🧪 10. Testing Scenarios

### Unit Tests
```python
# test_ticket_state_machine.py

def test_take_action_success():
    """Test successful take action on NEW ticket"""
    ticket = create_ticket_in_state(TicketState.NEW)
    result = take_ticket(ticket.id, analyst_id="analyst1")
    assert result.success == True
    assert ticket.state == TicketState.OPEN
    assert ticket.owner == "analyst1"

def test_take_action_fail_already_owned():
    """Test take action fails if ticket has owner"""
    ticket = create_ticket_in_state(TicketState.NEW)
    ticket.owner = "analyst2"
    result = take_ticket(ticket.id, analyst_id="analyst1")
    assert result.success == False
    assert "already has owner" in result.error_message

def test_reopen_on_resolved_reply():
    """Test auto-reopen when reporter replies to RESOLVED ticket"""
    ticket = create_ticket_in_state(TicketState.RESOLVED)
    result = process_incoming_email(
        from_email=ticket.reporter_email,
        subject=f"Re: Test [{ticket.ticket_id}]",
        content="Additional question"
    )
    assert ticket.state == TicketState.OPEN
    assert ticket.substatus == SubStatus.AWAITING_ANALYST

def test_color_logic_green():
    """Test green color for recent AWAITING_REPORTER"""
    ticket = create_ticket_with_substatus(SubStatus.AWAITING_REPORTER)
    ticket.substatus_changed_at = datetime.now() - timedelta(hours=12)
    color = get_substatus_color(ticket)
    assert color == "GREEN"

def test_color_logic_yellow():
    """Test yellow color for overdue AWAITING_REPORTER"""
    ticket = create_ticket_with_substatus(SubStatus.AWAITING_REPORTER)
    ticket.substatus_changed_at = datetime.now() - timedelta(hours=30)
    color = get_substatus_color(ticket)
    assert color == "YELLOW"
```

### Integration Tests
```python
# test_email_integration.py

def test_email_creates_new_ticket():
    """Test incoming email without ticket ID creates new ticket"""
    email = create_test_email(
        from_email="reporter@example.com",
        subject="System down",
        body="Our website is not responding"
    )
    result = process_incoming_email(email)
    ticket = get_ticket_by_id(result.ticket_id)
    assert ticket.state == TicketState.NEW
    assert ticket.reporter_email == "reporter@example.com"

def test_email_updates_existing_ticket():
    """Test incoming email with ticket ID updates existing ticket"""
    existing_ticket = create_ticket(state=TicketState.OPEN)
    email = create_test_email(
        from_email=existing_ticket.reporter_email,
        subject=f"Re: Issue [{ existing_ticket.ticket_id}]",
        body="Still having problems"
    )
    process_incoming_email(email)
    ticket = get_ticket_by_id(existing_ticket.ticket_id)
    assert ticket.substatus == SubStatus.AWAITING_ANALYST
```

---

## 📚 Additional Resources

### Database Indexes
```sql
-- Performance optimization indexes
CREATE INDEX idx_tickets_state ON tickets(state) WHERE is_hidden = false;
CREATE INDEX idx_tickets_substatus ON tickets(substatus) WHERE is_hidden = false;
CREATE INDEX idx_tickets_owner ON tickets(owner) WHERE state = 'OPEN';
CREATE INDEX idx_tickets_substatus_time ON tickets(substatus_changed_at) 
    WHERE substatus = 'AWAITING_REPORTER';
CREATE INDEX idx_tickets_created ON tickets(created_at DESC);

-- Full-text search index
CREATE INDEX idx_tickets_search ON tickets USING gin(
    to_tsvector('english', subject || ' ' || ticket_id)
);
```

### Useful SQL Queries

```sql
-- Get overdue tickets (>24h in AWAITING_REPORTER)
SELECT * FROM tickets
WHERE substatus = 'AWAITING_REPORTER'
AND substatus_changed_at < NOW() - INTERVAL '24 hours'
AND is_hidden = false
ORDER BY substatus_changed_at ASC;

-- Get analyst workload
SELECT owner, COUNT(*) as active_tickets
FROM tickets
WHERE state = 'OPEN' AND is_hidden = false
GROUP BY owner
ORDER BY active_tickets DESC;

-- Get average resolution time
SELECT 
    AVG(EXTRACT(EPOCH FROM (resolved_at - created_at))/3600) as avg_hours
FROM tickets
WHERE state = 'RESOLVED'
AND resolved_at > NOW() - INTERVAL '30 days';
```

---

## 🔄 Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2025-10-29 | Initial technical specification |

---

**END OF DOCUMENT**
