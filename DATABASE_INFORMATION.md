# CSIRT Demo Application - Database Information

**Database Type:** SQLite  
**Database Location:** `/Users/petersprajc/razvoj3/SE/csirt_demo/instance/csirt_demo.db`  
**Database Size:** 192 KB (196,608 bytes)  
**Last Modified:** November 12, 2025  

---

## 📊 Database Overview

### Technology Stack
- **Database Engine:** SQLite 3.x
- **ORM:** SQLAlchemy (Flask-SQLAlchemy)
- **Python Interface:** sqlite3 module
- **Location:** Flask instance folder (standard Flask convention)

### Configuration
**File:** `app.py`
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csirt_demo.db'
```

**Actual Path Resolution:**
```
sqlite:///csirt_demo.db
    ↓
/Users/petersprajc/razvoj3/SE/csirt_demo/instance/csirt_demo.db
```

Flask automatically creates the `instance/` directory for application-specific data.

---

## 🗃️ Database Schema

### Tables Overview (21 tables total)

| Table Name | Purpose | Records |
|------------|---------|---------|
| **cim_cases** | Case management (CIM) | Primary incident cases |
| **cim_correspondence** | Email threads for cases | Communications |
| **cim_state_history** | State transition audit trail | History tracking |
| **cim_bulk_operations** | Bulk case operations | Batch processing |
| **cim_bulk_operation_cases** | Individual bulk results | Operation tracking |
| **inc_incidents** | Incident management (INC) | Security incidents |
| **inc_timeline** | Incident event timeline | Activity log |
| **inc_cim_links** | Case-Incident relationships | Links |
| **inc_inv_links** | Incident-Investigation links | Links |
| **inc_bulk_operations** | Bulk incident operations | Batch processing |
| **inc_bulk_operation_incidents** | Bulk operation results | Operation tracking |
| **inv_investigations** | Investigation actions (INV) | Takedown actions |
| **inv_correspondence** | Investigation communications | Email tracking |
| **inv_messages** | Investigation email messages | Email content |
| **inv_attachments** | Email attachments | File metadata |
| **inv_templates** | Email templates | Communication templates |
| **inv_verifications** | Action verification tracking | Quality assurance |
| **provider_contacts** | Service provider contacts | Contact directory |
| **users** | System users (analysts) | User accounts |

---

## 🔍 Detailed Schema

### Core Application Tables

#### 1. **cim_cases** (Case Management)
Primary table for security incident cases.

**Key Fields:**
- `cim_number` (PK) - Case ID (e.g., CIM-2025-04523)
- `reporter_email` - Who reported the incident
- `subject` - Case title
- `initial_report` - Initial description
- **State Fields:**
  - `status` - NEW, OPEN, RESOLVED, CLOSED, HIDDEN
  - `substatus` - in_progress, awaiting_reporter, awaiting_analyst
  - `status_changed_at` - Timestamp
  - `status_changed_by` - Username
- **Tracking:**
  - `linked_inc` - Linked incident (if escalated)
  - `escalation_date` - When escalated
  - `owner_name` - Case owner
  - `assigned_to` - Assigned analyst
  - `iteration_count` - Email back-and-forth count
- **Timestamps:** created_at, updated_at

**Related Tables:**
- cim_correspondence (1:many)
- cim_state_history (1:many)
- inc_cim_links (1:many)

---

#### 2. **cim_correspondence** (Case Communications)
Tracks all emails and communications for cases.

**Key Fields:**
- `id` (PK) - Correspondence ID
- `cim_number` (FK) - Parent case
- `seq_id` - Sequence within case (1, 2, 3...)
- `direction` - inbound, outbound, internal
- `from_address` / `to_address` - Email addresses
- `subject` / `body` - Email content
- `message_id` - Email message ID
- **Work Tracking:**
  - `work_status` - unassigned, working, completed
  - `working_analyst` - Who's handling it
  - `taken_at` - When assigned
- **INC Integration:**
  - `inc_triggered` - Triggered by incident
  - `triggered_by_inc` - Which incident
  - `bulk_reply_id` - Bulk operation ID
- **Timestamp:** timestamp

---

#### 3. **cim_state_history** (State Audit Trail)
Complete history of all state changes (v1.7.5+).

**Key Fields:**
- `id` (PK)
- `cim_number` (FK)
- `previous_state` / `new_state`
- `previous_substatus` / `new_substatus`
- `changed_by` (FK to users)
- `changed_at`
- `transition_type` - manual, automatic, system
- `trigger` - What caused the change
- `reason_comment` - Explanation
- `duration_in_previous` - Time in previous state (seconds)

**Use Case:** Complete audit trail for compliance, debugging workflow issues.

---

#### 4. **inc_incidents** (Incident Management)
Major security incidents that can have multiple linked cases.

**Key Fields:**
- `inc_number` (PK) - Incident ID (e.g., INC-2025-0891)
- `incident_type` - Type of incident
- `title` / `description`
- `severity` - low, medium, high, critical
- `priority` - p1, p2, p3, p4
- `status` - new, active, in_progress, resolved, closed
- **Ownership (v1.7.6):**
  - `owner` - Original creator (immutable)
  - `current_owner` - Current modifier (mutable)
  - `owner_name` / `current_owner_name`
- **Simple Status:**
  - `simple_status` - open, resolved (simplified view)
- **Commander:**
  - `incident_commander` - Who's leading
  - `assigned_to` - Assigned analyst
- **Linked Items:**
  - `linked_cim_count` - Number of linked cases
  - `linked_inv_count` - Number of linked investigations
- **IOCs:**
  - `iocs_json` - JSON field for indicators of compromise
- **Timestamps:** created_at, updated_at

---

#### 5. **inc_timeline** (Incident Activity Log)
Timeline of all events/actions on an incident.

**Key Fields:**
- `id` (PK)
- `inc_number` (FK)
- `entry_type` - cim_event, inv_event, inc_action, status_change
- `description` - Event description
- `actor` - Who performed the action
- `icon` - Display icon
- **Related Items:**
  - `related_cim` - Linked case number
  - `related_inv` - Linked investigation number
- **Bulk Operations:**
  - `bulk_action_type`
  - `bulk_reply_id`
  - `affected_cases_count`
- **Timestamp:** timestamp

---

#### 6. **inv_investigations** (Investigation/Takedown Actions)
Tracks abuse reports and takedown actions.

**Key Fields:**
- `inv_number` (PK) - Investigation ID (e.g., INV-2025-00001)
- `action_type` - abuse_report_takedown, legal_action, etc.
- `title` / `description`
- `status` - draft, in_progress, sent, completed, closed
- `priority` - p1-p4
- **Target:**
  - `target_asset` - Domain/IP being reported
  - `target_asset_type` - domain, ip, url, email
- **Provider:**
  - `provider_name` - Hosting provider
  - `provider_contact` - Abuse contact
  - `provider_response` - Response from provider
- **Linked Items:**
  - `primary_incident` - Main incident
  - `linked_incidents` - JSON array of linked incidents
- **Timestamps:** created_at, updated_at, sent_at, responded_at

---

### Supporting Tables

#### 7. **users** (Analysts/Users)
User accounts for the system.

**Key Fields:**
- `username` (PK) - Unique username
- `full_name` - Display name
- `role` - analyst1, analyst2, analyst3 (permission levels)
- `email` - Contact email
- `login_password` - Simple password (demo only!)
- `active` - Account status
- `created_at`

**Current Users:**
- John Doe (analyst3)
- Alice Smith (analyst2)  
- Bob Johnson (analyst1)

---

#### 8. **inc_cim_links** (Case-Incident Links)
Links between CIM cases and INC incidents.

**Key Fields:**
- `id` (PK)
- `inc_number` (FK)
- `cim_number` (FK)
- `linked_by` - Who created the link
- `linked_at` - When linked
- `link_reason` - Why linked
- `link_status` - active, inactive
- `is_primary` - Primary case for incident

---

#### 9. **Bulk Operation Tables**
Track batch operations on cases/incidents.

**cim_bulk_operations:**
- Tracks bulk actions (take, reply, escalate)
- Records operation metadata
- Links to individual case results

**cim_bulk_operation_cases:**
- Individual case results from bulk operation
- Outcome tracking (success, failed, skipped)
- Error messages

**inc_bulk_operations / inc_bulk_operation_incidents:**
- Same pattern for incident bulk operations

---

### Investigation Support Tables

#### 10. **inv_messages** (Investigation Emails)
Email messages sent/received during investigations.

**Key Fields:**
- `inv_number` (FK)
- `direction` - outbound, inbound
- `sender_email` / `recipient_email`
- `subject` / `body` / `html_body`
- `status` - draft, sent, delivered, failed
- `sent_at` / `received_at`

#### 11. **inv_attachments** (Email Attachments)
File attachments for investigation emails.

**Key Fields:**
- `message_id` (FK to inv_messages)
- `filename` / `content_type` / `file_size`
- `file_path` - Storage location

#### 12. **inv_templates** (Email Templates)
Pre-defined email templates for investigations.

**Key Fields:**
- `name` - Template name
- `action_type` - Which type of investigation
- `subject_template` / `body_template`
- `variables` - Available template variables
- `is_active`

#### 13. **provider_contacts** (Provider Directory)
Contact information for hosting providers.

**Key Fields:**
- `provider_name` / `provider_type`
- `abuse_email` / `abuse_phone` / `website`
- `country` - ISO country code
- **Statistics:**
  - `investigations_count`
  - `successful_takedowns`
  - `avg_response_time_hours`
  - `response_rate_percent`
- `status` - active, inactive, unresponsive

---

## 🔄 Relationship Diagram

```
users
  ├─→ cim_cases (assigned_to)
  │     ├─→ cim_correspondence (cim_number)
  │     ├─→ cim_state_history (cim_number)
  │     └─→ inc_cim_links (cim_number)
  │           └─→ inc_incidents (inc_number)
  │                 ├─→ inc_timeline (inc_number)
  │                 └─→ inc_inv_links (inc_number)
  │                       └─→ inv_investigations (inv_number)
  │                             ├─→ inv_correspondence
  │                             ├─→ inv_messages
  │                             │     └─→ inv_attachments
  │                             └─→ inv_verifications
  │
  ├─→ inc_incidents (assigned_to, owner, current_owner)
  └─→ inv_investigations (assigned_to)
```

---

## 💾 Backup Strategy

### Current Backups
Located in `/Users/petersprajc/razvoj3/SE/csirt_demo/instance/`:

1. `csirt_demo_backup_20251031_121306.db` - Latest backup (Oct 31)
2. `csirt_demo_backup_before_v1.4_20251011_142808.db` - Pre v1.4
3. `csirt_demo_backup_before_v1.5_20251011_201814.db` - Pre v1.5
4. `csirt_demo_backup_v1_7_6_pre.db` - Pre v1.7.6

### Backup Process
**Script:** `backup_version.sh`

```bash
# Manual backup
cd /Users/petersprajc/razvoj3/SE/csirt_demo
./backup_version.sh

# Or copy directly
cp instance/csirt_demo.db instance/csirt_demo_backup_$(date +%Y%m%d_%H%M%S).db
```

---

## 🛠️ Database Management

### Access SQLite Database

**Command Line:**
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
sqlite3 instance/csirt_demo.db

# Common commands
.tables                    # List all tables
.schema table_name         # Show table schema
SELECT * FROM users;       # Query data
.quit                      # Exit
```

**Python:**
```python
import sqlite3
conn = sqlite3.connect('instance/csirt_demo.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM users")
print(cursor.fetchall())
conn.close()
```

**Flask Shell:**
```bash
flask shell
>>> from models import *
>>> User.query.all()
>>> CIMCase.query.filter_by(status='open').all()
```

---

### Migration History

**Major Schema Changes:**

1. **v1.4** - Added `owner_name` field to CIMCase
2. **v1.5** - Added bulk operation support (6 new tables)
3. **v1.7.5** - Added `substatus` and state history tracking
4. **v1.7.6** - Added INC ownership and status fields
5. **v1.7.9** - Removed `escalated_to_inc` status (cleanup)

**Migration Scripts:**
- `migrate_v1.4_add_owner_name.py`
- `migrate_v1.5_bulk_support.py`
- `migrate_v1.7.6_inc_owner_status.py`
- `v1.7.5_fix_status_migration.py`
- `fix_escalated_cases.py` (v1.7.9)

---

## 📊 Current Data Statistics

**As of November 12, 2025:**

### Table Sizes
```sql
-- Get row counts
SELECT COUNT(*) FROM cim_cases;          -- ~10 cases
SELECT COUNT(*) FROM cim_correspondence; -- ~30 events
SELECT COUNT(*) FROM cim_state_history;  -- ~25 transitions
SELECT COUNT(*) FROM inc_incidents;      -- ~3 incidents
SELECT COUNT(*) FROM users;              -- 3 users
```

### Database Size: 192 KB
- Small demo database
- Room for thousands more records
- Fast query performance

---

## 🔐 Security Considerations

### SQLite Limitations
⚠️ **Not suitable for production with:**
- Multiple concurrent writers
- High transaction volume
- Network access requirements
- Advanced security features

### For Production, Consider:
- **PostgreSQL** - Robust, ACID-compliant
- **MySQL/MariaDB** - Widely supported
- **SQL Server** - Enterprise features

### Current Setup
✅ **Good for:**
- Demo/prototype applications
- Development environment
- Single-user scenarios
- Small team collaboration
- Learning/training

❌ **Not recommended for:**
- Production CSIRT operations
- Multi-user concurrent access
- Mission-critical workflows
- High availability requirements

---

## 🔄 Migration to Production Database

### Switch to PostgreSQL

**1. Install psycopg2:**
```bash
pip install psycopg2-binary
```

**2. Update app.py:**
```python
# Replace SQLite config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csirt_demo.db'

# With PostgreSQL config
app.config['SQLALCHEMY_DATABASE_URI'] = \
    'postgresql://username:password@localhost/csirt_demo'
```

**3. Export/Import Data:**
```bash
# Export from SQLite
sqlite3 instance/csirt_demo.db .dump > dump.sql

# Import to PostgreSQL (may need adjustments)
psql csirt_demo < dump.sql
```

**4. Test Migration:**
```bash
# Create tables
flask shell
>>> from models import db
>>> db.create_all()

# Verify
>>> User.query.all()
```

---

## 📝 Database Documentation Files

Related documentation:
- `models.py` - Complete ORM definitions
- `check_schema.py` - Schema verification script
- `verify_schema.py` - Schema validation
- Various migration scripts in root directory

---

## 🎯 Key Takeaways

### Current Setup
✅ **SQLite database** - Simple, file-based  
✅ **192 KB size** - Small, manageable  
✅ **21 tables** - Comprehensive schema  
✅ **Full ORM** - SQLAlchemy models  
✅ **Backup ready** - Multiple backups available  

### Production Readiness
⚠️ **Demo/Development only**  
🔄 **Migration path available** - PostgreSQL ready  
📊 **Schema is production-grade** - Just needs better DB  
🛡️ **Security considerations** - Needs hardening for prod  

---

**Database Type:** SQLite 3.x  
**Location:** `instance/csirt_demo.db`  
**Status:** ✅ Working, Demo-Ready  
**Recommendation:** Migrate to PostgreSQL for production use
