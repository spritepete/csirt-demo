# Diagram 4 Exports - Response & Communication Flow

This directory contains exported versions of **Diagram 4: Response & Communication Flow** from the CSIRT Ticketing System documentation.

## 📁 Files

### 4.1 Analyst Sends Response
- **4.1_analyst_sends_response.mmd** - Mermaid source file
- **4.1_analyst_sends_response.html** - Interactive HTML version (opens in browser)

### 4.2 Bulk Response Action  
- **4.2_bulk_response_action.mmd** - Mermaid source file
- **4.2_bulk_response_action.html** - Interactive HTML version (opens in browser)

---

## 🎨 How to View & Export

### Method 1: Open HTML in Browser (Easiest)
```bash
# Open in default browser
open 4.1_analyst_sends_response.html
open 4.2_bulk_response_action.html

# Or double-click the files in Finder
```

Then take a screenshot:
- **macOS**: `Cmd+Shift+4` → Select diagram area
- **Windows**: `Win+Shift+S` → Select diagram area

### Method 2: Export to PNG/SVG using Mermaid CLI
```bash
# Install mermaid-cli (one-time)
npm install -g @mermaid-js/mermaid-cli

# Export diagram 4.1 to PNG
mmdc -i 4.1_analyst_sends_response.mmd -o 4.1_analyst_sends_response.png

# Export diagram 4.2 to PNG
mmdc -i 4.2_bulk_response_action.mmd -o 4.2_bulk_response_action.png

# Export to SVG (scalable)
mmdc -i 4.1_analyst_sends_response.mmd -o 4.1_analyst_sends_response.svg
mmdc -i 4.2_bulk_response_action.mmd -o 4.2_bulk_response_action.svg

# High resolution PNG (for printing)
mmdc -i 4.1_analyst_sends_response.mmd -o 4.1_analyst_sends_response.png -w 2400 -H 1600
```

### Method 3: Use Online Mermaid Editor
1. Go to https://mermaid.live
2. Copy contents of `.mmd` file
3. Paste into editor
4. Click "Download PNG" or "Download SVG"

### Method 4: VSCode Preview
```bash
# Install extension (one-time)
code --install-extension bierner.markdown-mermaid

# Open .mmd file in VSCode
code 4.1_analyst_sends_response.mmd

# View preview: Cmd+K V (macOS) or Ctrl+K V (Windows)
```

---

## 📊 Diagram Descriptions

### 4.1 Analyst Sends Response
**Purpose**: Shows the complete workflow when an analyst sends a response to a ticket reporter.

**Key Steps**:
1. Fetch and validate ticket (must be NEW or OPEN)
2. Compose and send email via SMTP
3. Append to ticket thread
4. Update substatus to AWAITING_REPORTER
5. Start 24-hour timer (Green → Yellow color transition)
6. Log action and update UI

**Visual Highlights**:
- 🟢 Green nodes: Successful substatus update (fresh response)
- Error handling for invalid states and SMTP failures
- Database commit point clearly marked

### 4.2 Bulk Response Action
**Purpose**: Shows how to send the same response message to multiple tickets simultaneously.

**Key Steps**:
1. Display bulk action modal with preview
2. Validate ticket selection
3. Loop through each selected ticket
4. Filter by state (OPEN always allowed, RESOLVED optional)
5. Send response or skip with reason
6. Aggregate success/failure counts
7. Display detailed results to analyst

**Visual Highlights**:
- 🟢 Green nodes: Successful sends
- 🔴 Red nodes: Failed/skipped tickets
- Loop structure showing ticket iteration
- State-based filtering logic (NEW/OPEN/RESOLVED/HIDDEN)

---

## 🔍 What These Diagrams Show

Both diagrams illustrate the **communication layer** of the CSIRT ticketing system:

### Response Flow (4.1)
- Email integration (SMTP gateway)
- Thread management (conversation history)
- Substatus state machine (AWAITING_REPORTER)
- Time-based color logic trigger (24h timer)
- Audit trail logging

### Bulk Operations (4.2)
- Multi-ticket processing with validation
- State-based filtering rules
- Success/failure tracking
- Optional inclusion of RESOLVED tickets
- Result aggregation and reporting

---

## 🛠️ Technical Notes

### Color Coding in Diagrams
- **Green (#a5d6a7)**: Successful operations, AWAITING_REPORTER substatus
- **Red (#ffcdd2)**: Errors, failed operations, urgent states
- **Yellow (#fdd835)**: Warnings, overdue states
- **Blue (#e3f2fd)**: NEW state
- **Cyan (#81c784)**: Response sending operation

### Database Operations
Both diagrams show explicit database commit points:
- `[(Commit to Database)]` - Transaction boundaries
- Important for understanding rollback points on errors

### Error Handling
Each diagram includes:
- Validation checks (state, owner, email delivery)
- Error paths with descriptive messages
- Retry/fallback logic indicators

---

## 📝 Integration with Main Documentation

These diagrams are extracted from:
- **Source**: `../TICKET_SYSTEM_FLOW_DIAGRAM.md` (Section 4)
- **Related**: See sections 3 (Analyst Actions) and 5 (Substatus Logic)
- **Context**: Part of complete ticketing system architecture

---

## 💡 Tips for Presentations

1. **For Technical Review**: Use SVG exports (scalable, crisp text)
2. **For Documentation**: Use PNG exports (universal compatibility)
3. **For Web**: Embed HTML files (interactive, zoomable)
4. **For Printing**: Use high-res PNG (2400x1600 or larger)

---

## ❓ Need Help?

- **Mermaid Syntax**: https://mermaid.js.org/intro/
- **CLI Documentation**: https://github.com/mermaid-js/mermaid-cli
- **Main Documentation**: `../README.md`

---

**Generated**: 2025-10-29  
**Source**: CSIRT Email Ticketing System - Technical Specification  
**Version**: 1.0
