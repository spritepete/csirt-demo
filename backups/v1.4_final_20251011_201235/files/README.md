# CSIRT Platform Demo Application v1.0

**Fully functional demonstration of 3-app CSIRT platform**  
Built on Flask | SQLite | Email Simulation

---

## Quick Start

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo

# 1. Initialize database with demo data
python3 demo_data.py

# 2. Start application
python3 app.py

# 3. Open browser
# http://localhost:5002
```

## 📚 Documentation & Tutorials

**New to the system? Start here:**
- 📖 **[Quick Tutorial](QUICK_TUTORIAL.md)** - Get started in 10 minutes!
- 📘 **[User Guide](USER_GUIDE.md)** - Complete documentation with step-by-step guides

**Quick Login (Passwordless!):**
- Click any user card on login page for instant access
- Available users: `admin`, `jdoe`, `asmith`, `mjohnson`
- Or manually enter any username

**Project Documentation:**
- [User Implementation Progress](USER_IMPLEMENTATION_PROGRESS.md)
- [Latest Session Summary](SESSION_SUMMARY_2025-10-09.md)
- [Phase 5 Complete](PHASE5_IMPLEMENTATION_SUMMARY.md)

---

## What's Included

### CIM - Case Management (Purple)
- Dashboard with statistics
- **Create new cases manually**
- View case details with timeline
- Send emails to reporters
- **Escalate to incidents**

### INC - Incident Coordination (Orange)
- Incident dashboard
- **Create incidents** from cases
- Unified timeline (all events)
- **Bulk actions** on linked cases

### INV - Investigation (Green)
- Investigation dashboard
- Send emails to providers
- Provider performance metrics
- Communication tracking

---

## Demo Data

**Included:**
- 10 CIM cases (various statuses)
- 1 INC incident (linked to 3 cases)
- 1 INV investigation
- 3 provider contacts

**Test Workflows:**
1. Create new case → Escalate to incident
2. View INC-2025-0891 → Execute bulk action
3. View INV-2025-00234 → Send email

---

## Features

✅ Manual case creation  
✅ Case-to-incident escalation (new/existing)  
✅ Bulk email actions  
✅ Unified timeline across apps  
✅ Email simulation (no real SMTP)  
✅ Provider database  
✅ Status management  

---

## Architecture

**Modular Design:**
- `app.py` - Main Flask app
- `models.py` - Database (10 tables)
- `cim_routes.py` - CIM endpoints
- `inc_routes.py` - INC endpoints
- `inv_routes.py` - INV endpoints
- `email_sim.py` - Email simulator

**Database:** SQLite (portable)  
**Templates:** 8 Jinja2 templates  
**Email:** In-memory simulation

---

## API Endpoints

### CIM
- `GET /cim` - Dashboard
- `GET /cim/<cim_number>` - Case detail
- `POST /api/cim/cases/create` - Create case
- `POST /api/cim/cases/<cim_number>/send-email` - Send email
- `POST /api/cim/cases/<cim_number>/link-incident` - Escalate

### INC
- `GET /inc` - Dashboard
- `GET /inc/<inc_number>` - Incident detail
- `POST /api/inc/create` - Create incident
- `POST /api/inc/<inc_number>/bulk-action` - Bulk action

### INV
- `GET /inv` - Dashboard
- `GET /inv/<inv_number>` - Investigation detail
- `POST /api/inv/<inv_number>/send-email` - Send to provider

---

## Key Workflows

### Create & Escalate Case
1. CIM dashboard → "➕ Create New Case"
2. Fill form → Submit
3. Case detail → "⬆️ Escalate to Incident"
4. Choose: Create new OR Link to existing

### Bulk Actions
1. INC dashboard → Click incident
2. View linked cases
3. "⚡ Bulk Actions" → Select action
4. All linked cases updated

### External Communication
1. INV dashboard → Click investigation
2. View provider info & metrics
3. "📧 Send Initial Request"
4. Timeline updated

---

## Email Simulation

All emails stored in memory:
```python
from email_sim import email_sim
email_sim.sent_emails  # All sent emails
```

Message-ID format: `<cim04523-001@csirt.company.com>`

No real SMTP - perfect for demos!

---

## File Structure

```
csirt_demo/
├── app.py              # Main Flask app
├── models.py           # Database models
├── email_sim.py        # Email simulator
├── cim_routes.py       # CIM endpoints
├── inc_routes.py       # INC endpoints
├── inv_routes.py       # INV endpoints
├── demo_data.py        # Data generator
├── csirt_demo.db       # SQLite database
├── templates/          # 8 HTML templates
├── PROGRESS.md         # Status & docs
└── README.md           # This file
```

---

## Dependencies

```bash
pip3 install Flask Flask-SQLAlchemy
```

**Requirements:**
- Python 3.9+
- Flask 3.0+
- Flask-SQLAlchemy 3.1+

---

## Troubleshooting

**Port in use?**
Edit `app.py` and change port number.

**Database errors?**
```bash
rm csirt_demo.db
python3 demo_data.py
```

**Module not found?**
```bash
pip3 install Flask Flask-SQLAlchemy
```

---

## Documentation

**Full docs:** `/Users/petersprajc/razvoj3/SE/`
- `01_SYSTEM_ARCHITECTURE_OVERVIEW.md`
- `02_CIM_APP_DETAILED_DOCUMENTATION.md`
- `03_INC_APP_DETAILED_DOCUMENTATION.md`
- `04_INV_APP_DETAILED_DOCUMENTATION.md`

---

## Version

**v1.0** (2025-10-02)
- Initial release
- All core features complete
- Production-ready demo

---

## License & Usage

Demo application for CSIRT platform concept.  
Based on technical documentation in parent directory.

---

**Status:** ✅ Complete | **Ready For:** Demo & Testing
