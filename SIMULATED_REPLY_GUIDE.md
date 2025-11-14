# Simulated Reporter Reply Tool

**Version**: v1.7.6.7  
**File**: `simulated_reply.py`  
**Location**: `/Users/petersprajc/razvoj3/SE/csirt_demo/`

---

## Purpose

Simulate a reporter replying to cases in **"OPEN / Awaiting Reporter"** state. This will automatically transition the case to **"OPEN / Awaiting Analyst"**.

---

## Usage

### 1. Interactive Mode (Recommended)
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 simulated_reply.py
```

**Features**:
- Shows list of all cases awaiting reporter
- Select specific case to reply to
- Option to enter custom reply message
- Or reply to all cases at once

### 2. Simulate Specific Case
```bash
python3 simulated_reply.py CIM-2025-04505
```

### 3. Simulate All Cases
```bash
python3 simulated_reply.py --all
```

### 4. Help
```bash
python3 simulated_reply.py --help
```

---

## What It Does

### Automatic State Transition:
```
🟢 OPEN / Awaiting Reporter
        ↓
    (Reporter replies)
        ↓
🔴 OPEN / Awaiting Analyst
```

### Actions Performed:
1. ✅ Creates inbound correspondence from reporter
2. ✅ Increments case iteration count
3. ✅ Triggers state transition via `state_manager`
4. ✅ Changes substatus: `awaiting_reporter` → `awaiting_analyst`
5. ✅ Records state change in history
6. ✅ Updates timestamps

---

## Example Output

### Interactive Mode:
```
================================================================================
🔄 Simulate Reporter Reply - CSIRT Demo System v1.7.6.7
================================================================================

📋 Found 2 case(s) awaiting reporter response:

#    CIM Number           Subject                                            Owner               
===============================================================================================
1    CIM-2025-04505       Credential harvesting attempt                      John Doe            
2    CIM-2025-04507       Possible malware in email attachment               John Doe            

================================================================================

Select a case to simulate reply:
  • Enter case number (1-2)
  • Enter 'all' to simulate replies for all cases
  • Enter 'q' to quit

Your choice: 1

📧 Simulating reply for CIM-2025-04505...

Enter custom reply message (or press Enter for default):
Thanks for the information. The issue has been resolved on our end.

📧 Simulating inbound email from reporter...
   From: m.davis@company.com
   To: csirt@company.com
   Subject: Re: Credential harvesting attempt
   Message ID: <reporter-reply-04505-003@reporter.com>

🔄 Triggering state transition...

✅ Reporter reply simulated successfully!
   State: awaiting_reporter → awaiting_analyst
   New state: open / awaiting_analyst

================================================================================
```

### Specific Case Mode:
```bash
$ python3 simulated_reply.py CIM-2025-04505

================================================================================
🔄 Simulate Reporter Reply - CSIRT Demo System v1.7.6.7
================================================================================

📧 Simulating inbound email from reporter...
   From: m.davis@company.com
   To: csirt@company.com
   Subject: Re: Credential harvesting attempt
   Message ID: <reporter-reply-04505-003@reporter.com>

🔄 Triggering state transition...

✅ Reporter reply simulated successfully!
   State: awaiting_reporter → awaiting_analyst
   New state: open / awaiting_analyst

================================================================================
```

### All Cases Mode:
```bash
$ python3 simulated_reply.py --all

📋 Found 3 case(s) awaiting reporter response:
...

⚠️  About to simulate replies for 3 case(s)
Continue? (yes/no): yes

================================================================================

📧 Processing CIM-2025-04505...
✅ Reporter reply simulated successfully!
   State: awaiting_reporter → awaiting_analyst

📧 Processing CIM-2025-04507...
✅ Reporter reply simulated successfully!
   State: awaiting_reporter → awaiting_analyst

📧 Processing CIM-2025-04509...
✅ Reporter reply simulated successfully!
   State: awaiting_reporter → awaiting_analyst

================================================================================

📊 Summary:
   ✅ Success: 3
   ❌ Failed: 0
   📋 Total: 3
```

---

## Requirements

- **Case must be in**: `status='open'` AND `substatus='awaiting_reporter'`
- **Case must have**: Valid reporter email address
- **Server**: Does NOT need to be running (uses direct database access)

---

## Testing Flow

### Complete Test Scenario:

1. **Take a case**:
   ```
   Status: NEW → OPEN / In Progress
   ```

2. **Send reply to reporter**:
   ```
   Status: OPEN / In Progress → OPEN / Awaiting Reporter
   ```

3. **Run simulated reply**:
   ```bash
   python3 simulated_reply.py
   # Select the case
   ```
   
   ```
   Status: OPEN / Awaiting Reporter → OPEN / Awaiting Analyst
   ```

4. **Verify in browser**:
   - Refresh http://localhost:5002/cim
   - Case badge should show: 🔴 **OPEN / Awaiting Analyst**
   - Correspondence timeline should show inbound reply

---

## State Transitions Tested

| From State | Event | To State |
|------------|-------|----------|
| **OPEN / Awaiting Reporter** | Reporter replies | **OPEN / Awaiting Analyst** 🔴 |
| **RESOLVED** | Reporter replies | **OPEN / Awaiting Analyst** 🔴 (auto-reopened) |

---

## Technical Details

### Database Changes:
```sql
-- Creates new correspondence record
INSERT INTO cim_correspondence (
    direction='inbound',
    from_address='reporter@company.com',
    ...
);

-- Updates case
UPDATE cim_cases SET
    substatus = 'awaiting_analyst',
    substatus_changed_at = NOW(),
    iteration_count = iteration_count + 1,
    ...
WHERE cim_number = 'CIM-2025-XXXXX';

-- Creates state history
INSERT INTO cim_state_history (...);
```

### State Manager Function:
```python
receive_email_from_reporter(cim_number)
    ↓
change_case_state(
    new_substatus='awaiting_analyst',
    trigger='email_received_from_reporter'
)
```

---

## Error Handling

The script handles common errors:

**Case not found**:
```
❌ Case CIM-2025-99999 not found
```

**Wrong state**:
```
❌ Case is not awaiting reporter response (current: open/in_progress)
```

**No reporter email**:
```
❌ Case has no reporter email address
```

---

## Files Modified

- **Created**: `simulated_reply.py` (255 lines)
- **Uses**: 
  - `app.py` - Flask app context
  - `models.py` - Database models
  - `state_manager.py` - State transition logic

---

## Integration with Demo System

This script complements:
- ✅ v1.7.6.4 - Real-time substatus updates
- ✅ v1.7.6.5 - Reply substatus fix
- ✅ v1.7.6.7 - Auto-assignment on reply

**Full workflow test**:
1. Take case (In Progress)
2. Send reply (Awaiting Reporter)
3. Run simulation (Awaiting Analyst)
4. Verify real-time badge updates ✨

---

## Quick Commands

**List all cases awaiting reporter**:
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 -c "from simulated_reply import list_awaiting_reporter_cases; list_awaiting_reporter_cases()"
```

**Simulate one case**:
```bash
python3 simulated_reply.py CIM-2025-04505
```

**Simulate all cases**:
```bash
python3 simulated_reply.py --all
```

---

## Notes

- ✅ **Safe to run multiple times** on same case (creates new correspondence each time)
- ✅ **Idempotent state transitions** (won't break if already in awaiting_analyst)
- ✅ **Works with server running or stopped** (direct database access)
- ✅ **Automatically updates state history** for tracking
- ✅ **Real-time updates** visible in browser after refresh

---

## Production Use

This script is designed for **testing and demonstration**. In production:
- Real reporter emails would come via email integration
- Could be adapted for email polling systems
- Useful for QA testing and demo scenarios

---

## Success! 🎉

The simulation tool is ready to test the complete substatus workflow:

**NEW** → **In Progress** → **Awaiting Reporter** → **Awaiting Analyst** → **Resolved**

All transitions now work with real-time updates! ✨
