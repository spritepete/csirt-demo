# CSIRT Ticketing System - Technical Documentation

This directory contains complete technical specifications and flow diagrams for implementing the CSIRT email ticketing system.

## 📁 Files Overview

### 1. **TICKET_SYSTEM_FLOW_DIAGRAM.md** (MAIN DOCUMENT)
**Complete technical specification with 10 detailed Mermaid diagrams**

Contains:
- Main state machine diagram
- Email processing workflows
- All analyst action flows (Take, Steal, Reject, Close)
- Substatus color logic
- Database transaction flows
- API endpoint specifications
- Implementation checklist (6-week plan)
- Testing scenarios with code examples
- SQL optimization queries

**Best for:** Full system understanding, implementation planning

---

### 2. **QUICK_REFERENCE.md**
**Condensed cheat sheet for developers**

Contains:
- State transition rules table
- Key function signatures
- Essential database schema
- Common SQL queries
- API endpoints summary
- Performance tips
- Troubleshooting guide

**Best for:** Daily development reference, quick lookups

---

## 🚀 How to View Diagrams

### Option 1: VSCode (Recommended)
1. Install extension: "Markdown Preview Mermaid Support"
2. Open `.md` file
3. Press `Cmd+Shift+V` (Mac) or `Ctrl+Shift+V` (Windows)

### Option 2: GitHub/GitLab
- Native Mermaid rendering when pushed to repo
- Just view the file in web interface

### Option 3: Online Editor
- Copy diagram code
- Paste into [mermaid.live](https://mermaid.live)
- Export as PNG/SVG if needed

### Option 4: Command Line Export
```bash
# Install mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# Export diagram to PNG
mmdc -i TICKET_SYSTEM_FLOW_DIAGRAM.md -o diagrams.png

# Export to SVG
mmdc -i TICKET_SYSTEM_FLOW_DIAGRAM.md -o diagrams.svg
```

---

## 🎯 Quick Start for Developers

### Understanding the System (30 minutes)
1. Read **QUICK_REFERENCE.md** (5 min) - Get core concepts
2. Review main state diagram in **TICKET_SYSTEM_FLOW_DIAGRAM.md** (10 min)
3. Study email processing flow (10 min)
4. Review analyst action workflows (5 min)

### Implementation Planning (2 hours)
1. Read full **TICKET_SYSTEM_FLOW_DIAGRAM.md**
2. Review database schema section
3. Study API endpoint specifications
4. Check implementation checklist for phasing

### During Development
- Keep **QUICK_REFERENCE.md** open for function signatures
- Reference specific diagrams for edge cases
- Use SQL query examples for dashboard views

---

## 📊 Diagram Types Included

| Diagram Type | Use Case |
|--------------|----------|
| State Machine | Understanding ticket lifecycle |
| Flowchart | Email processing logic, action workflows |
| Sequence | Database transactions, email integration |
| Entity Relationship | Database schema reference |

---

## 🔑 Key Concepts

### States
- **NEW**: No owner, awaiting assignment
- **OPEN**: Has owner, work in progress
- **RESOLVED**: Case closed
- **HIDDEN**: Soft deleted (rejected/discarded)

### Substatus (Only for NEW/OPEN)
- **AWAITING_REPORTER**: Analyst sent response, waiting for reply
- **AWAITING_ANALYST**: Reporter replied, needs analyst action

### Color Logic
- 🔴 **RED**: AWAITING_ANALYST (always urgent)
- 🟢 **GREEN**: AWAITING_REPORTER < 24h (fresh)
- 🟡 **YELLOW**: AWAITING_REPORTER ≥ 24h (overdue)

---

## 🛠️ Implementation Phases

### Phase 1: Core Engine (Week 1-2)
Database + Email Integration + Basic State Machine

### Phase 2: Analyst Actions (Week 3)
Take, Steal, Close, Reject, Response Sending

### Phase 3: Substatus & Colors (Week 4)
Time-based color logic + Background jobs

### Phase 4: UI & Dashboard (Week 5)
Queue views + Filtering + Search

### Phase 5: Advanced Features (Week 6+)
Bulk actions + Metrics + Notifications

---

## 📝 Development Workflow

```bash
# 1. Setup development environment
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Create database
createdb csirt_tickets
psql -d csirt_tickets -f schema/create_tables.sql

# 3. Configure environment
cp .env.example .env
# Edit .env with SMTP, IMAP, database credentials

# 4. Run development server
uvicorn app.main:app --reload --port 8000

# 5. Test endpoints
curl http://localhost:8000/api/v1/tickets
```

---

## 🧪 Testing

See **TICKET_SYSTEM_FLOW_DIAGRAM.md** section 10 for:
- Unit test examples
- Integration test scenarios
- Critical test case checklist

---

## 📚 Additional Resources

- **Swimlane Turbine Integration**: Check `/Users/petersprajc/razvoj3/SE/Turbine/` for canvas automation
- **Flask Prototype**: Earlier prototypes in `/Users/petersprajc/razvoj3/SE/csirt_demo/`
- **API HAR Files**: Reverse-engineered endpoints in project docs

---

## ❓ Questions or Issues?

1. Check **QUICK_REFERENCE.md** troubleshooting section
2. Review specific diagram for workflow logic
3. Search for error patterns in testing scenarios

---

**Last Updated:** 2025-10-29  
**Version:** 1.0  
**Status:** Ready for Implementation
