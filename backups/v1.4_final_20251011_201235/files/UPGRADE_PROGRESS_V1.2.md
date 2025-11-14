# CSIRT Demo App - Minor Upgrade v1.2
## Progress Tracking Document - Role-Based Access Control

**Upgrade Goals:**
1. Add role-based user management (analyst1, analyst2, analyst3)
2. Assign CIM cases, INC incidents, and INV investigations to specific roles
3. Implement simple session-based authentication
4. Role-based UI filtering and assignment logic

**Start Date:** 2025-10-08
**Target Completion:** TBD
**Status:** 🔄 IN PROGRESS

---

## Pre-Implementation Verification

### ✅ What's Already Complete (v1.1)
- [x] Database models for CIM, INC, INV
- [x] Basic CRUD operations for all three apps
- [x] Create INV from INC functionality
- [x] Bulk reply to CIM cases from INC
- [x] Timeline tracking in INC
- [x] Basic demo data generation

### 📋 Current Version Status
- **Version:** 1.1
- **Database:** SQLite at `instance/csirt_demo.db`
- **Server:** Flask running on port 5002
- **Models:** CIMCase, INCIncident, INVInvestigation with relationships

---

## Task Breakdown - v1.2 Upgrade

### Phase 1: Database & Models Enhancement ✅ COMPLETED
**Estimated Time:** 30 minutes
**Actual Time:** 15 minutes

#### Task 1.1: Add User model for roles
**Status:** ✅ COMPLETED (2025-10-08)
**Estimated Time:** 15 minutes
**Actual Time:** 5 minutes

Changes completed in `models.py`:
- [x] Created `User` model with fields:
  - `username` (primary key)
  - `full_name`
  - `role` (analyst1, analyst2, analyst3)
  - `email`
  - `active` status
  - `created_at` timestamp
- [x] Added `login_password` field (simple password, not hashed for demo)

**Progress Notes:**
- ✅ User model added successfully with all required fields
- ✅ Relationships configured: User.cim_cases, User.inc_incidents, User.inv_investigations

---

#### Task 1.2: Add role assignment fields to existing models
**Status:** ✅ COMPLETED (2025-10-08)
**Estimated Time:** 15 minutes
**Actual Time:** 10 minutes

Changes completed in `models.py`:
- [x] Added `assigned_to` field to `CIMCase` model (foreign key to User)
- [x] Added `assigned_to` field to `INCIncident` model (foreign key to User)
- [x] Added `assigned_to` field to `INVInvestigation` model (foreign key to User)
- [x] Added `assignment_date` timestamp to all three models
- [x] Added relationships configured in User model

**Progress Notes:**
- ✅ All three models updated with assigned_to and assignment_date fields
- ✅ Foreign key relationships properly configured
- ✅ Backward compatible - existing data will have NULL assigned_to (unassigned state)

---

### Phase 2: Authentication System ⏳ NOT STARTED
**Estimated Time:** 45 minutes

#### Task 2.1: Create login system
**Status:** ⬜ NOT STARTED
**Estimated Time:** 25 minutes

Changes needed in `app.py` and new routes:
- [ ] Add session management configuration
- [ ] Create `/login` route (GET + POST)
- [ ] Create `/logout` route
- [ ] Add `login_required` decorator function
- [ ] Create `templates/login.html` page

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 2.2: Update main dashboard with user context
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Changes needed:
- [ ] Update index route to show user-specific stats
- [ ] Add "My Cases", "My Incidents", "My Investigations" counters
- [ ] Add current user info display in navbar
- [ ] Update `templates/base.html` to show logged-in user
- [ ] Update `templates/index.html` with role-based views

**Progress Notes:**
- _Will be logged here when started_

---

### Phase 3: CIM App Role Integration ⏳ NOT STARTED
**Estimated Time:** 45 minutes

#### Task 3.1: Add assignment logic to CIM routes
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Changes needed in `cim_routes.py`:
- [ ] Update `/cim` list view to show assigned_to info
- [ ] Add filter by "My Cases" and "Unassigned"
- [ ] Add "Assign to Me" button in CIM list
- [ ] Add "Assign to Analyst" dropdown in detail view
- [ ] API endpoint `/api/cim/<cim_number>/assign` for assignment

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 3.2: Update CIM templates with role info
**Status:** ⬜ NOT STARTED
**Estimated Time:** 25 minutes

Changes needed in templates:
- [ ] Update `templates/cim_app.html` to show assignment column
- [ ] Add assignment filter buttons
- [ ] Update `templates/cim_detail.html` to show assigned analyst
- [ ] Add assignment change UI with dropdown
- [ ] Add visual indicators for "My Cases" vs "Others"

**Progress Notes:**
- _Will be logged here when started_

---

### Phase 4: INC App Role Integration ⏳ NOT STARTED
**Estimated Time:** 45 minutes

#### Task 4.1: Add assignment logic to INC routes
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Changes needed in `inc_routes.py`:
- [ ] Update `/inc` list view to show incident_commander as assigned_to
- [ ] Add filter by "My Incidents" and "Unassigned"
- [ ] Add "Assign to Me" button
- [ ] Add "Transfer Incident" functionality
- [ ] API endpoint `/api/inc/<inc_number>/assign`

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 4.2: Update INC templates with role info
**Status:** ⬜ NOT STARTED
**Estimated Time:** 25 minutes

Changes needed in templates:
- [ ] Update `templates/inc_app.html` to show assignment column
- [ ] Add filter buttons for role-based views
- [ ] Update `templates/inc_detail.html` with assignment UI
- [ ] Add timeline entry when incident is assigned/transferred
- [ ] Visual indicators for incident ownership

**Progress Notes:**
- _Will be logged here when started_

---

### Phase 5: INV App Role Integration ⏳ NOT STARTED
**Estimated Time:** 45 minutes

#### Task 5.1: Add assignment logic to INV routes
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Changes needed in `inv_routes.py`:
- [ ] Auto-assign new INV to current user creating it
- [ ] Update `/inv` list view to show assigned_to
- [ ] Add filter by "My Investigations" and "Unassigned"
- [ ] Add "Assign to Me" button
- [ ] API endpoint `/api/inv/<inv_number>/assign`

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 5.2: Update INV templates with role info
**Status:** ⬜ NOT STARTED
**Estimated Time:** 25 minutes

Changes needed in templates:
- [ ] Update `templates/inv_app.html` to show assignment
- [ ] Add role-based filtering UI
- [ ] Update `templates/inv_detail.html` with assigned analyst info
- [ ] Add assignment change dropdown
- [ ] Visual ownership indicators

**Progress Notes:**
- _Will be logged here when started_

---

### Phase 6: Demo Data & Testing ⏳ NOT STARTED
**Estimated Time:** 40 minutes

#### Task 6.1: Create demo users and update demo data
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Changes needed in `demo_data.py`:
- [ ] Add function to create 3 demo users:
  - analyst1 (password: analyst1)
  - analyst2 (password: analyst2)
  - analyst3 (password: analyst3)
- [ ] Update existing demo data to assign items to different users
- [ ] Ensure balanced distribution across roles

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 6.2: Create database migration script
**Status:** ⬜ NOT STARTED
**Estimated Time:** 20 minutes

Create new file `migrate_to_v1.2.py`:
- [ ] Script to add new User table
- [ ] Script to add assignment fields to existing tables
- [ ] Script to create default users
- [ ] Preserve existing data
- [ ] Add verification checks

**Progress Notes:**
- _Will be logged here when started_

---

### Phase 7: Documentation & Final Testing ⏳ NOT STARTED
**Estimated Time:** 30 minutes

#### Task 7.1: Create v1.2 README
**Status:** ⬜ NOT STARTED
**Estimated Time:** 15 minutes

Create `README_V1.2.md`:
- [ ] Document new role-based features
- [ ] Login instructions with demo credentials
- [ ] Role assignment workflows
- [ ] Screenshots/examples of role filtering

**Progress Notes:**
- _Will be logged here when started_

---

#### Task 7.2: End-to-end testing
**Status:** ⬜ NOT STARTED
**Estimated Time:** 15 minutes

Testing checklist:
- [ ] Login as analyst1, analyst2, analyst3
- [ ] Verify role-based filtering works
- [ ] Test assignment/reassignment flows
- [ ] Verify "My Items" views are correct
- [ ] Test cross-app workflows with roles
- [ ] Verify logout functionality

**Progress Notes:**
- _Will be logged here when started_

---

## Total Time Estimate
- Phase 1: 30 minutes
- Phase 2: 45 minutes
- Phase 3: 45 minutes
- Phase 4: 45 minutes
- Phase 5: 45 minutes
- Phase 6: 40 minutes
- Phase 7: 30 minutes
**TOTAL: ~4.5 hours**

---

## Implementation Notes

### Design Decisions
1. **Simple Authentication:** Using session-based auth without password hashing (this is a demo)
2. **Three Roles:** analyst1, analyst2, analyst3 (can be expanded later)
3. **Assignment Model:** Each item (CIM/INC/INV) can be assigned to one user at a time
4. **Auto-assignment:** New items can be auto-assigned based on round-robin or workload
5. **Backward Compatibility:** Existing unassigned items remain accessible to all users

### Database Schema Changes
- New table: `users`
- Modified tables: `cim_cases`, `inc_incidents`, `inv_investigations`
- Foreign keys: `assigned_to` → `users.username`

---

## Completion Log
- **Phase 1.1:** ⏳ Pending
- **Phase 1.2:** ⏳ Pending
- (Will be updated as tasks complete)

---

## Next Steps
1. Start with Phase 1: Database & Models Enhancement
2. Run migration script to update database
3. Proceed sequentially through phases
4. Test after each phase before moving to next

**Ready to begin Phase 1!**
