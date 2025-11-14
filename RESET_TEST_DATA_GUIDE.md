# Reset Test Dataset Tool

**Version**: v1.7.6.7  
**File**: `reset_test_data.py`  
**Location**: `/Users/petersprajc/razvoj3/SE/csirt_demo/`

---

## Purpose

Reset the entire demo database to a clean state with fresh test data. All CIM cases will be reset to **NEW** status with **no owner**, perfect for testing and demonstrations.

---

## Usage

### 1. Full Reset (Recommended)
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 reset_test_data.py
```

**What it does**:
- ✅ Stops server automatically
- ✅ Clears all data (users, CIM, INC, INV)
- ✅ Regenerates fresh test data
- ✅ Forces all cases to NEW/unassigned
- ✅ Restarts server automatically

### 2. Force Reset (Skip Confirmation)
```bash
python3 reset_test_data.py --force
```

### 3. Partial Reset (Keep Users & INC/INV)
```bash
python3 reset_test_data.py --keep-users --keep-inc
```
Only resets CIM cases, keeps everything else.

### 4. Reset Without Server Control
```bash
python3 reset_test_data.py --no-server-stop
```
Manual server management (useful if running server separately).

### 5. Custom Port
```bash
python3 reset_test_data.py --port 5003
```

### 6. Help
```bash
python3 reset_test_data.py --help
```

---

## Command Options

| Option | Description |
|--------|-------------|
| `--force` | Skip confirmation prompt |
| `--keep-users` | Keep existing user accounts |
| `--keep-inc` | Keep INC and INV data (only reset CIM) |
| `--no-server-stop` | Don't stop/start server automatically |
| `--port PORT` | Specify server port (default: 5002) |
| `-h`, `--help` | Show help message |

---

## Example Output

### Full Reset:
```bash
$ python3 reset_test_data.py

================================================================================
🔄 Reset Test Dataset - CSIRT Demo System v1.7.6.7
================================================================================
ℹ️  Checking current database state...

────────────────────────────────────────────────────────────────────────────────
📊 Current State
────────────────────────────────────────────────────────────────────────────────
  Users:                4
  CIM Cases:            10
  CIM Correspondence:   15
  CIM State History:    8
  CIM NEW status:       2
  CIM OPEN status:      8
  CIM Assigned:         6
────────────────────────────────────────────────────────────────────────────────

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
⚠️  WARNING: This will DELETE all case data and reset to fresh test data!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

Continue with reset? (yes/no): yes
✅  Reset confirmed

================================================================================
🔄 Starting Reset Process...
================================================================================

🛑  Stopping server on port 5002...
🔍  Found server process (PID: 10438)
✅  Server stopped successfully
🔄  Running full database reset...
🗑️  Clearing all tables...
✅  Tables recreated
📝  Generating demo data...
✅  Demo data generated
🔄  Resetting CIM cases to NEW/unassigned...
🗑️  Deleted 15 correspondence records
🗑️  Deleted 8 state history records
✅  Reset 10 cases to NEW/unassigned

────────────────────────────────────────────────────────────────────────────────
📊 Final State
────────────────────────────────────────────────────────────────────────────────
  Users:                4
  CIM Cases:            10
  CIM Correspondence:   0
  CIM State History:    0
  CIM NEW status:       10
  CIM OPEN status:      0
  CIM Assigned:         0
────────────────────────────────────────────────────────────────────────────────

================================================================================
🚀  Starting server on port 5002...
✅  Server started successfully (PID: 11234)
🌐  URL: http://localhost:5002

================================================================================
✅ Reset Complete!
================================================================================

🎉 Success! Database reset with 10 fresh CIM cases
🌐 Server running at: http://localhost:5002
👤 Test users: john, alice, bob, mike (password: test123)
📋 All cases are: NEW / unassigned / ready for testing

================================================================================
```

### Partial Reset (CIM Only):
```bash
$ python3 reset_test_data.py --keep-users --keep-inc

...
📝  Partial reset: CIM cases only
🔄  Resetting CIM cases to NEW/unassigned...
🗑️  Deleted 15 correspondence records
🗑️  Deleted 8 state history records
✅  Reset 10 cases to NEW/unassigned
...
```

---

## What Gets Reset

### Full Reset (`python3 reset_test_data.py`):
```
✅ Users (4 test accounts recreated)
✅ CIM Cases (10 fresh cases)
✅ CIM Correspondence (all deleted)
✅ CIM State History (all deleted)
✅ INC Incidents (recreated)
✅ INV Investigations (recreated)
```

### Partial Reset (`--keep-users --keep-inc`):
```
⏭️ Users (kept as-is)
✅ CIM Cases (reset to NEW/unassigned)
✅ CIM Correspondence (all deleted)
✅ CIM State History (all deleted)
⏭️ INC Incidents (kept as-is)
⏭️ INV Investigations (kept as-is)
```

---

## Test Users Created

After full reset, these users are available:

| Username | Password | Full Name | Role |
|----------|----------|-----------|------|
| `john` | `test123` | John Doe | Analyst |
| `alice` | `test123` | Alice Smith | Analyst |
| `bob` | `test123` | Bob Johnson | Analyst |
| `mike` | `test123` | Mike Davis | Analyst |

---

## Fresh CIM Cases

After reset, **10 CIM cases** are created, all with:
- ✅ Status: **NEW**
- ✅ Substatus: **None**
- ✅ Owner: **nobody** (unassigned)
- ✅ No correspondence
- ✅ No state history

**Case Numbers**: CIM-2025-04500 through CIM-2025-04509

---

## When to Use

### Use Full Reset When:
- ✅ Starting fresh testing session
- ✅ Before live demonstrations
- ✅ After messy testing that corrupted data
- ✅ Need clean slate for QA testing

### Use Partial Reset When:
- ✅ Want to keep user accounts
- ✅ Testing only CIM workflows
- ✅ Quick reset between test runs
- ✅ Preserve INC/INV data

---

## Workflow Integration

### Complete Test Cycle:

```bash
# 1. Reset database to clean state
python3 reset_test_data.py --force

# 2. Open browser and test
# http://localhost:5002/cim

# 3. Test case lifecycle
# Take → Reply → Simulate Reporter Reply → Resolve

# 4. Reset again for next test
python3 reset_test_data.py --force
```

---

## Safety Features

### Confirmation Prompt:
```
⚠️  WARNING: This will DELETE all case data and reset to fresh test data!

Continue with reset? (yes/no):
```

**Skip with**: `--force`

### Before/After Statistics:
Shows database state before and after reset for verification.

### Automatic Server Management:
- Stops server before reset
- Restarts server after reset
- Reports success/failure
- Skip with `--no-server-stop`

---

## Technical Details

### Reset Process:

1. **Stop Server** (if `--no-server-stop` not set)
   ```bash
   lsof -ti:5002 | xargs kill -9
   ```

2. **Clear Database**
   ```python
   db.drop_all()
   db.create_all()
   ```

3. **Generate Demo Data**
   ```python
   import demo_data
   demo_data.generate_demo_data()
   ```

4. **Force CIM to NEW**
   ```python
   for case in CIMCase.query.all():
       case.status = 'new'
       case.substatus = None
       case.assigned_to = None
       case.owner_name = None
   ```

5. **Start Server** (if `--no-server-stop` not set)
   ```bash
   python3 app.py --host 0.0.0.0 --port 5002
   ```

---

## Troubleshooting

### Server Won't Stop:
```bash
# Manual stop
lsof -ti:5002 | xargs kill -9

# Then run with --no-server-stop
python3 reset_test_data.py --no-server-stop
```

### Server Won't Start:
```bash
# Check if port is in use
lsof -i:5002

# Start manually
python3 app.py --host 0.0.0.0 --port 5002
```

### Permission Errors:
```bash
# Make sure script is executable
chmod +x reset_test_data.py

# Run with python3 explicitly
python3 reset_test_data.py
```

### Database Locked:
```bash
# Stop all server processes
pkill -f "python3 app.py"

# Then retry
python3 reset_test_data.py
```

---

## Testing Scenarios

### Scenario 1: Daily Testing
```bash
# Morning: Fresh start
python3 reset_test_data.py --force

# Day: Test workflows
# ...

# Evening: Reset for tomorrow
python3 reset_test_data.py --force
```

### Scenario 2: Live Demo
```bash
# 5 minutes before demo
python3 reset_test_data.py --force

# Demo with clean data
# http://localhost:5002/cim
```

### Scenario 3: QA Testing
```bash
# Test cycle 1
python3 reset_test_data.py --force
# ... run tests ...

# Test cycle 2
python3 reset_test_data.py --force
# ... run tests ...

# Repeat as needed
```

### Scenario 4: Development
```bash
# Keep users, reset CIM only
python3 reset_test_data.py --keep-users --keep-inc --force

# Quick reset without server restart
python3 reset_test_data.py --no-server-stop --force
```

---

## Integration with Other Tools

### Combined with Simulated Reply:
```bash
# 1. Reset data
python3 reset_test_data.py --force

# 2. Take case and send reply (browser)

# 3. Simulate reporter response
python3 simulated_reply.py CIM-2025-04500

# 4. Verify state transition
# Open browser and check badge
```

### Automation Script:
```bash
#!/bin/bash
# test_full_cycle.sh

echo "Resetting database..."
python3 reset_test_data.py --force

echo "Waiting for server..."
sleep 3

echo "Opening browser..."
open http://localhost:5002/cim

echo "Ready for testing!"
```

---

## Files Modified

### What Gets Deleted:
- ✅ All CIM correspondence
- ✅ All CIM state history  
- ✅ All CIM assignments
- ✅ All CIM substatus data
- ✅ (Optional) All users, INC, INV data

### What Gets Created:
- ✅ 4 test user accounts
- ✅ 10 fresh CIM cases
- ✅ 1 INC incident template
- ✅ 1 INV investigation template
- ✅ 3 provider records

---

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success - reset complete |
| `1` | Cancelled by user or error |

---

## Environment

- **Python**: 3.x required
- **Database**: SQLite (instance/csirt_demo.db)
- **Server**: Flask development server
- **Port**: Default 5002 (configurable)

---

## Comparison: Reset vs Simulated Reply

| Feature | reset_test_data.py | simulated_reply.py |
|---------|-------------------|-------------------|
| **Purpose** | Clean slate | Test state transitions |
| **Server** | Stops & restarts | Runs without server |
| **Data** | Deletes everything | Adds correspondence |
| **Use Case** | Start fresh | Continue testing |
| **Frequency** | Daily/per demo | Multiple times per session |

---

## Quick Reference

### Most Common Commands:

**Full reset with auto-confirm**:
```bash
python3 reset_test_data.py --force
```

**CIM-only reset**:
```bash
python3 reset_test_data.py --keep-users --keep-inc --force
```

**Manual server control**:
```bash
python3 reset_test_data.py --no-server-stop --force
```

**Check what would change**:
```bash
python3 reset_test_data.py
# See statistics, then cancel at prompt
```

---

## Success! 🎉

You now have a comprehensive tool to reset your test environment!

### Complete Testing Workflow:
```
1. 🔄 Reset Database (reset_test_data.py)
2. 🌐 Open Browser (http://localhost:5002/cim)
3. 📋 Test Workflows (Take, Reply, etc.)
4. 📧 Simulate Replies (simulated_reply.py)
5. ✅ Verify Results
6. 🔄 Reset and Repeat
```

**Both tools work together perfectly for comprehensive testing!** ✨
