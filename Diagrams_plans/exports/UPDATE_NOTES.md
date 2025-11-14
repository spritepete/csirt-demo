# INC → CIM Update Guide
**Date:** 2025-10-30  
**Purpose:** Change all ticket ID prefixes from INC to CIM

---

## 🎯 What's Changing

**Before:** Ticket IDs used `INC-YYYY-NNNNNN` format  
**After:** Ticket IDs use `CIM-YYYY-NNNNNN` format

### Why?
- **CIM** = Case/Item Management (L1 individual email tickets)
- **INC** = Incident (L2 wrapper for multiple CIM tickets - future scope)

---

## 🚀 Quick Update (Automatic)

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports
chmod +x update_inc_to_cim.sh
./update_inc_to_cim.sh
```

This will:
- ✅ Update all documentation files
- ✅ Update all Mermaid diagram sources (.mmd files)
- ✅ Update HTML files
- ✅ Regenerate PNG/SVG exports
- ✅ Create backups (.backup extension)

---

## 📝 Manual Update (If script fails)

### Pattern Replacements Needed:

| Find | Replace |
|------|---------|
| `INC-YYYY-NNNNNN` | `CIM-YYYY-NNNNNN` |
| `INC-2025-000001` | `CIM-2025-000001` |
| `INC-2025-000123` | `CIM-2025-000123` |
| `[INC-` | `[CIM-` |
| `Regex: INC-\d{4}-\d{6}` | `Regex: CIM-\d{4}-\d{6}` |
| `Format: INC` | `Format: CIM` |

### Files to Update:

#### 📚 Main Documentation:
```
/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/
├── TICKET_SYSTEM_FLOW_DIAGRAM.md
├── QUICK_REFERENCE.md
└── README.md
```

#### 📊 Exports Documentation:
```
/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports/
├── INDEX.md
├── EXPORT_SUMMARY.md
├── README.md
└── index.html
```

#### 🎨 Mermaid Diagram Sources:
```
/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports/
├── 1_main_state_machine.mmd
├── 2_email_processing_flow.mmd
├── 3.1_take_action.mmd
├── 3.2_steal_action.mmd
├── 3.3_reject_action.mmd
├── 3.4_close_action.mmd
├── 4.1_analyst_sends_response_clean.mmd
├── 4.2_bulk_response_action_clean.mmd
├── 5.1_color_determination.mmd
├── 5.2_timer_update_logic.mmd
├── 6.1_dashboard_queries.mmd
├── 6.2_search_implementation.mmd
├── 7.1_db_transaction.mmd
└── 7.2_email_transaction.mmd
```

#### 🌐 HTML Files:
```
/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports/
├── index.html
├── 4.1_analyst_sends_response.html
└── 4.2_bulk_response_action.html
```

---

## ✏️ Specific Changes by Context

### 1. Email Subject Examples
```diff
- Subject: Re: Issue [INC-2025-000001]
+ Subject: Re: Issue [CIM-2025-000001]
```

### 2. Regex Patterns
```diff
- Regex: \[INC-\d{4}-\d{6}\]
+ Regex: \[CIM-\d{4}-\d{6}\]
```

### 3. Code Examples
```diff
- def generate_ticket_id() -> str:
-     return f"INC-{year}-{sequence:06d}"
+ def generate_cim_id() -> str:
+     return f"CIM-{year}-{sequence:06d}"

- ticket_id = "INC-2025-000001"
+ ticket_id = "CIM-2025-000001"
```

### 4. Database Schema
```diff
- ticket_id VARCHAR(20) PRIMARY KEY,  -- INC-2025-000001
+ ticket_id VARCHAR(20) PRIMARY KEY,  -- CIM-2025-000001

- CREATE TABLE tickets (
+ CREATE TABLE cim_tickets (
```

### 5. Comments & Documentation
```diff
- # INC ticket format: INC-YYYY-NNNNNN
+ # CIM ticket format: CIM-YYYY-NNNNNN

- Ticket ID extraction (e.g., "INC-2025-001234")
+ Ticket ID extraction (e.g., "CIM-2025-001234")
```

---

## 🔍 Verification Checklist

After updating, verify:

### ✅ Documentation
- [ ] No mentions of `INC-YYYY` pattern
- [ ] All examples use `CIM-2025-NNNNNN` format
- [ ] Regex patterns updated to match CIM
- [ ] Function names updated (generate_cim_id, etc.)

### ✅ Diagrams  
- [ ] Flowchart text boxes show CIM-2025-NNNNNN
- [ ] Email examples use CIM prefix
- [ ] Mermaid source files (.mmd) updated
- [ ] HTML interactive diagrams updated

### ✅ Code Examples
- [ ] Variable names use cim_id or ticket_id
- [ ] String literals use CIM prefix
- [ ] Comments reference CIM tickets
- [ ] Database table names updated

### ✅ Exports
- [ ] PNG/SVG files regenerated with CIM prefix
- [ ] HTML index.html shows CIM in diagrams
- [ ] INDEX.md and README.md updated

---

## 🔄 Regenerate Diagram Exports

After updating .mmd files, regenerate PNG/SVG:

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports

# Regenerate all diagrams
./batch_export.sh

# Or regenerate individual diagram:
mmdc -i 2_email_processing_flow.mmd -o 2_email_processing_flow.png -b transparent
mmdc -i 2_email_processing_flow.mmd -o 2_email_processing_flow.svg
```

---

## 💾 Backup & Recovery

### Backups Created:
The script creates `.backup` files for safety:
```
TICKET_SYSTEM_FLOW_DIAGRAM.md.backup
index.html.backup
1_main_state_machine.mmd.backup
(etc.)
```

### To Restore Original Files:
```bash
# Restore all backups
for file in *.backup; do
    mv "$file" "${file%.backup}"
done

# Or restore specific file:
mv TICKET_SYSTEM_FLOW_DIAGRAM.md.backup TICKET_SYSTEM_FLOW_DIAGRAM.md
```

### To Remove Backups (after verification):
```bash
find . -name "*.backup" -delete
```

---

## 📋 Before/After Examples

### Email Processing Flow Diagram
**Before:**
```mermaid
Parse --> ExtractID{Extract Ticket ID Regex INC-YYYY-NNNNNN}
GenID[Generate Ticket ID Format: INC-YYYY-NNNNNN]
```

**After:**
```mermaid
Parse --> ExtractID{Extract Ticket ID Regex CIM-YYYY-NNNNNN}
GenID[Generate Ticket ID Format: CIM-YYYY-NNNNNN]
```

### Code Example
**Before:**
```python
def extract_ticket_id(subject: str) -> Optional[str]:
    pattern = r'\[INC-\d{4}-\d{6}\]'
    # ...
    
ticket_id = "INC-2025-000123"
```

**After:**
```python
def extract_cim_id(subject: str) -> Optional[str]:
    pattern = r'\[CIM-\d{4}-\d{6}\]'
    # ...
    
cim_id = "CIM-2025-000123"
```

### Email Subject
**Before:**
```
To: reporter@company.com
Subject: Re: Server issue [INC-2025-000001]
```

**After:**
```
To: reporter@company.com
Subject: Re: Server issue [CIM-2025-000001]
```

---

## 🎯 Expected Results

After update, you should see:

### ✅ All Documentation
- Consistent CIM prefix everywhere
- Updated code examples
- Updated regex patterns
- Updated database schema examples

### ✅ All Diagrams
- Email flow shows CIM ticket creation
- State diagram references CIM tickets
- All examples use CIM-2025-NNNNNN format

### ✅ Working System
- HTML interactive diagrams work
- PNG/SVG exports match documentation
- No broken references

---

## ❗ Important Notes

### What NOT to Change:
- ❌ Don't change "Incident" when referring to the concept
- ❌ Don't change `INC_Incident` class name (L2 future feature)
- ❌ Don't change historical context mentioning INC as L2 layer

### Keep These References:
```python
# CORRECT - Keep INC references for L2 layer (future):
class INC_Incident:
    """Parent - Groups multiple CIM tickets"""
    incident_id: str  # INC-2025-000050 (future scope)
```

### Focus on L1 (CIM) Changes Only:
- ✅ Email ticketing uses CIM
- ✅ Ticket ID generation uses CIM
- ✅ Email subjects use CIM
- ✅ Database tables use cim_tickets
- ⏳ INC remains for future L2 incident management

---

## 🚀 Quick Command Reference

```bash
# Update all files
./update_inc_to_cim.sh

# Verify changes
grep -r "INC-2025" . | grep -v ".backup" | grep -v "INC_Incident"

# Regenerate diagrams
./batch_export.sh

# Check specific file
grep "INC-" TICKET_SYSTEM_FLOW_DIAGRAM.md

# View changes made
diff TICKET_SYSTEM_FLOW_DIAGRAM.md TICKET_SYSTEM_FLOW_DIAGRAM.md.backup
```

---

## ✅ Success Criteria

Update is complete when:
- [ ] No `INC-YYYY-NNNNNN` patterns in code examples
- [ ] No `INC-2025-` in diagrams (except L2 INC_Incident class)
- [ ] All regex patterns use CIM prefix
- [ ] All email subjects show CIM prefix
- [ ] PNG/SVG diagrams regenerated
- [ ] HTML interactive diagrams updated
- [ ] Documentation consistent throughout

---

**Status:** Ready to execute  
**Estimated Time:** 2-3 minutes  
**Risk:** Low (backups created automatically)
