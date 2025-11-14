# 📍 Quick Reference - CSIRT Demo App v1.7.8.1

**Location:** `/Users/petersprajc/razvoj3/SE/csirt_demo/`  
**Current Version:** 1.7.8.1  
**Status:** ✅ Production Ready  
**Last Updated:** November 5, 2025

---

## ⚡ Quick Commands

### Start Server
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py --host 0.0.0.0 --port 5002
```

### Kill Server
```bash
lsof -ti:5002 | xargs kill -9 2>/dev/null && echo "✅ Server killed"
```

### Access URLs
- **Main:** http://127.0.0.1:5002
- **CIM:** http://127.0.0.1:5002/cim
- **INC:** http://127.0.0.1:5002/inc
- **INV:** http://127.0.0.1:5002/inv
- **Users:** http://127.0.0.1:5002/users

---

## 📚 Key Documentation Files

### Latest Version Docs
- **v1.7.8.1_COMPLETE_DOCUMENTATION.md** - Complete v1.7.8.1 reference (THIS IS THE MAIN DOC)
- **v1.7.8_CIM_RESOLVE_IMPLEMENTATION.md** - Original v1.7.8 plan
- **README.md** - Main application README
- **DOCUMENTATION_INDEX.md** - Doc navigation guide

### Quick Starts
- **QUICKSTART.md** - Ultra-fast deployment
- **QUICK_TUTORIAL.md** - 10-minute tutorial
- **USER_GUIDE.md** - Complete user guide

### Version History
- **VERSION_1.5_SUMMARY.md** - v1.5 features
- **VERSION_1.4_SUMMARY.md** - v1.4 features
- **VERSION_1.3_SUMMARY.md** - v1.3 features

---

## 🎯 Latest Features (v1.7.8.1)

### CIM Direct Resolve/Close ✅
- Resolve CIM cases without INC escalation
- Full state history tracking
- Correspondence audit trail
- Substatus auto-clearing

### Auto-Complete Events ✅ NEW!
- All non-completed events auto-complete on resolve
- No manual cleanup required
- Matches INC auto-close behavior
- Full user attribution

**Implementation:**
- Route: `/api/cim/cases/<cim_number>/change-state`
- File: `cim_routes.py` line 1864
- Function: `cim_change_state()`

---

## 📁 Project Structure

```
/Users/petersprajc/razvoj3/SE/csirt_demo/
├── app.py                    # Main Flask application
├── models.py                 # Database models
├── state_manager.py          # CIM state management
├── cim_routes.py             # CIM application routes ⭐ v1.7.8.1
├── inc_routes.py             # INC application routes
├── inv_routes.py             # INV application routes
├── user_routes.py            # User management routes
├── email_sim.py              # Email simulation system
├── demo_data.py              # Demo data population
├── csirt.db                  # SQLite database
├── templates/                # HTML templates
│   ├── cim_detail.html      # CIM case detail ⭐ UI buttons
│   ├── inc_detail.html      # INC incident detail
│   └── inv_detail.html      # INV investigation detail
└── instance/                 # Runtime data
    └── csirt_demo.db        # Active database
```

---

## 🗄️ Database Tables

### Core Tables
- **cim_cases** - CIM case management
- **cim_correspondence** - Email/events for CIM cases
- **cim_state_history** - CIM state change tracking ⭐ v1.7.8.1
- **inc_incidents** - INC incident management
- **inc_timeline** - INC activity log
- **inv_investigations** - INV investigation tracking
- **users** - User accounts

### Link Tables
- **inc_cim_links** - Links between INC and CIM
- **inc_inv_links** - Links between INC and INV

---

## 🔑 Test Users

**All users have NO PASSWORD** - Click card to login

- **admin** - Administrator (Admin Istrator)
- **jdoe** - Analyst (John Doe)
- **asmith** - Analyst (Alice Smith)  
- **mjohnson** - Analyst (Michael Johnson)
- **rjones** - Analyst (Robert Jones)
- **sbrown** - Analyst (Sarah Brown)

---

## 🧪 Quick Test Scenarios

### Test CIM Resolve (v1.7.8.1)
```bash
# 1. Start server
python3 app.py --host 0.0.0.0 --port 5002

# 2. Open browser
http://127.0.0.1:5002/cim/CIM-2025-04500

# 3. Click "↻ Reopen Case" (if resolved)

# 4. Click "✓ RESOLVED"

# 5. Verify:
# - Status badge shows "Resolved"
# - All events show "✅ Completed"
# - State history updated
# - Correspondence has new note
```

### Test INC Auto-Close (v1.7.6.3)
```bash
# 1. Create or find INC with linked CIM cases

# 2. Resolve the INC incident

# 3. Check linked CIM cases auto-resolved

# 4. Verify CIM events auto-completed
```

---

## 🐛 Common Issues & Fixes

### Server Won't Start - Port In Use
```bash
lsof -ti:5002 | xargs kill -9
sleep 2
python3 app.py --host 0.0.0.0 --port 5002
```

### Events Not Auto-Completing
**Fix:** Server needs restart after code changes
```bash
kill -9 $(lsof -ti:5002)
sleep 2
python3 app.py --host 0.0.0.0 --port 5002
```

### Database Locked
```bash
# Close all connections
pkill -f "python3 app.py"
sleep 2
# Restart
python3 app.py --host 0.0.0.0 --port 5002
```

---

## 📊 Database Queries

### Check case status
```sql
sqlite3 instance/csirt_demo.db "
SELECT cim_number, status, substatus, status_changed_by, status_changed_at
FROM cim_cases
ORDER BY created_at DESC
LIMIT 10;
"
```

### Check event completion
```sql
sqlite3 instance/csirt_demo.db "
SELECT cim_number, seq_id, direction, work_status, working_analyst
FROM cim_correspondence
WHERE cim_number = 'CIM-2025-04500'
ORDER BY seq_id;
"
```

### Check state history
```sql
sqlite3 instance/csirt_demo.db "
SELECT cim_number, previous_state, new_state, changed_by, changed_at, trigger
FROM cim_state_history
WHERE cim_number = 'CIM-2025-04500'
ORDER BY changed_at DESC;
"
```

---

## 🔍 Finding Documentation

### By Feature
- **CIM Resolve** → `v1.7.8.1_COMPLETE_DOCUMENTATION.md`
- **INC Auto-Close** → `v1.7.6.3_AUTO_CLOSE_CIM_PLAN.md`
- **Substatus** → `v1.7.6.4_IMPLEMENTATION_SUMMARY.md`
- **User Auth** → `PHASE1_USER_AUTH_COMPLETE.md`
- **Analyst Tracking** → `CIM_ANALYST_TRACKING_DOCS.md`

### By Version
- **v1.7.8.1** → `v1.7.8.1_COMPLETE_DOCUMENTATION.md` ⭐ LATEST
- **v1.7.6.9** → `v1.7.6.9_CIM_RESOLVE_BUTTONS.md`
- **v1.7.6.3** → `v1.7.6.3_AUTO_CLOSE_CIM_PLAN.md`
- **v1.5** → `VERSION_1.5_SUMMARY.md`
- **v1.3** → `VERSION_1.3_SUMMARY.md`

### By Topic
- **Getting Started** → `README.md`, `QUICKSTART.md`
- **User Guide** → `USER_GUIDE.md`, `QUICK_TUTORIAL.md`
- **API Docs** → `v1.7.8.1_COMPLETE_DOCUMENTATION.md` (API section)
- **Testing** → `v1.7.8.1_COMPLETE_DOCUMENTATION.md` (Testing section)

---

## 📦 Backup & Restore

### Create Backup
```bash
cp instance/csirt_demo.db instance/csirt_demo_backup_$(date +%Y%m%d_%H%M%S).db
```

### Restore Backup
```bash
cp instance/csirt_demo_backup_YYYYMMDD_HHMMSS.db instance/csirt_demo.db
```

### Reset Test Data
```bash
python3 reset_test_data.py
```

---

## 🎓 Learning Path

### New User (30 minutes)
1. Read `README.md` (5 min)
2. Read `QUICK_TUTORIAL.md` (10 min)
3. Login and explore UI (15 min)

### Developer (2 hours)
1. Read `README.md` (5 min)
2. Read `v1.7.8.1_COMPLETE_DOCUMENTATION.md` (30 min)
3. Review code in `cim_routes.py` (30 min)
4. Test all features (45 min)

### Admin/Manager (1 hour)
1. Read `README.md` (5 min)
2. Read `PROJECT_COMPLETION_REPORT.md` (20 min)
3. Review version docs (20 min)
4. Test core workflows (15 min)

---

## 🚀 Next Steps

### Planned Features (v1.8)
- Bulk operations for CIM cases
- Advanced filtering and search
- Export to PDF/Excel
- Email notifications
- API authentication tokens

### Future Enhancements (v2.0)
- Role-based access control
- Audit log viewer
- Metrics dashboard
- Integration with external systems
- Mobile-responsive UI

---

## 📞 Quick Help

### File Locations
**All paths relative to:** `/Users/petersprajc/razvoj3/SE/csirt_demo/`

### Port
**Default:** 5002  
**Change:** Edit `app.py` or use `--port` flag

### Database
**Location:** `instance/csirt_demo.db`  
**Type:** SQLite  
**Schema:** See `models.py`

### Logs
**Console:** stdout/stderr  
**File:** `server.log` (if enabled)

---

## ✅ Version Matrix

| Version | Date | Key Feature | Status |
|---------|------|-------------|--------|
| 1.7.8.1 | Nov 5, 2025 | Auto-complete events on resolve | ✅ Current |
| 1.7.8 | Nov 3, 2025 | CIM direct resolve/close | ✅ Stable |
| 1.7.6.9 | Oct 30, 2025 | CIM resolve UI buttons | ✅ Stable |
| 1.7.6.3 | Oct 28, 2025 | Auto-close CIM from INC | ✅ Stable |
| 1.7.5 | Oct 20, 2025 | CIM substatus management | ✅ Stable |
| 1.5 | Oct 15, 2025 | Bulk operations | ✅ Stable |
| 1.3 | Oct 10, 2025 | Event analyst tracking | ✅ Stable |

---

*Quick Reference Guide*  
*Version: 1.0*  
*Last Updated: November 5, 2025*

**For complete documentation, see:** `v1.7.8.1_COMPLETE_DOCUMENTATION.md`
