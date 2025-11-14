# CSIRT Demo Application - User Guide
**Version:** 1.2  
**Last Updated:** 2025-10-09

---

## 📋 Table of Contents

1. [Getting Started](#getting-started)
2. [User Accounts](#user-accounts)
3. [Quick Start Tutorial](#quick-start-tutorial)
4. [CIM - Case Management](#cim---case-management)
5. [INC - Incident Coordination](#inc---incident-coordination)
6. [INV - External Investigations](#inv---external-investigations)
7. [User Management](#user-management)
8. [Assignment Features](#assignment-features)

---

## 🚀 Getting Started

### Starting the Application

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```

### Accessing the Application

Open your browser and navigate to:
- **URL:** http://localhost:5002
- **Login Page:** http://localhost:5002/login

---

## 👥 User Accounts

### Demo User Credentials

| Username | Password | Role | Full Name | Description |
|----------|----------|------|-----------|-------------|
| `admin` | `admin123` | Admin | Admin User | Full system access, user management |
| `jdoe` | `demo123` | Analyst 1 | John Doe | Standard analyst access |
| `asmith` | `demo123` | Analyst 2 | Alice Smith | Standard analyst access |
| `mjohnson` | `demo123` | Analyst 3 | Mike Johnson | Standard analyst access |

### Role Permissions

**Admin Role:**
- Create, edit, and deactivate users
- Reset user passwords
- Full access to all CIM/INC/INV features
- View all assignments and statistics

**Analyst Roles (1, 2, 3):**
- Create and manage cases, incidents, investigations
- Assign items to users
- Send emails and communications
- Escalate cases to incidents
- View assigned items

---

## 📚 Quick Start Tutorial

### Tutorial 1: Basic Case Workflow (5 minutes)

**Scenario:** A user reports a suspicious phishing email

#### Step 1: Login
1. Go to http://localhost:5002/login
2. Username: `jdoe`
3. Password: `demo123`
4. Click **Login**

#### Step 2: Create a Case
1. Click **CIM** in the navigation menu
2. Click **➕ Create New Case** button
3. Fill in the form:
   - **Reporter Name:** John Smith
   - **Reporter Email:** john.smith@example.com
   - **Subject:** Suspicious phishing email
   - **Description:** User received email claiming to be from IT department requesting password reset
   - **Priority:** High
   - **Assign To:** Select yourself (John Doe)
4. Click **Create Case**

#### Step 3: View Case Details
1. You'll be redirected to the case detail page
2. Notice the case number (e.g., CIM-2025-00011)
3. Review the information displayed

#### Step 4: Send Email to Reporter
1. Click **📧 Send Email** button
2. Subject is pre-filled: "Re: Suspicious phishing email"
3. Type a response:
   ```
   Dear John,
   
   Thank you for reporting this suspicious email. We are investigating this matter.
   Please do not click any links or provide any information.
   
   We will update you shortly.
   
   Best regards,
   CSIRT Team
   ```
4. Click **Send**
5. Email appears in the correspondence timeline

#### Step 5: Change Assignment (Optional)
1. Click the **✏️** button next to "Assigned To"
2. Select a different user from the dropdown
3. Click **Assign**
4. Assignment updates immediately

**✅ Tutorial 1 Complete!** You've created a case, sent an email, and managed assignments.

---

### Tutorial 2: Incident Escalation (10 minutes)

**Scenario:** Multiple related phishing cases need to be coordinated

#### Step 1: Open Existing Case
1. Go to **CIM** dashboard
2. Click on any case to open it

#### Step 2: Escalate to Incident
1. Click **⬆️ Escalate to Incident** button
2. Select **Create New Incident** (default)
3. Fill in incident details:
   - **Incident Title:** Coordinated phishing campaign
   - **Severity:** High
   - **Assign To:** Select an analyst
4. Click **Escalate**

#### Step 3: View Incident
1. You'll be redirected to the incident detail page
2. Notice the incident number (e.g., INC-2025-0002)
3. See the linked CIM case in the "Linked CIM Cases" section

#### Step 4: Link Additional Cases
1. Go back to **CIM** dashboard
2. Open another case
3. Click **⬆️ Escalate to Incident**
4. Select **Link to Existing Incident**
5. Choose your incident from the dropdown
6. Click **Escalate**

#### Step 5: Bulk Reply to Cases
1. Go back to the incident detail page
2. Click **📧 Bulk Reply to Cases**
3. **Step 1 - Select Cases:**
   - Check the boxes for cases you want to email
   - Click **Next: Compose Message →**
4. **Step 2 - Compose Message:**
   - Select a template (e.g., "Status Update")
   - Customize the message if needed
   - Click **Send to X Cases**
5. Confirm sending

#### Step 6: Create Investigation
1. On the incident page, click **🎯 Create INV Action**
2. Fill in the form:
   - **Action Type:** Abuse Report / Takedown
   - **Title:** Takedown phishing domain
   - **Target Asset:** malicious-site.com
   - **Provider Name:** CloudFlare
   - **Provider Contact:** abuse@cloudflare.com
   - **Assign To:** Select an analyst
3. Click **Create Investigation**

**✅ Tutorial 2 Complete!** You've escalated cases, managed an incident, and created an investigation.

---

### Tutorial 3: User Management (Admin Only - 5 minutes)

**Scenario:** Create a new analyst user

#### Step 1: Login as Admin
1. Logout if currently logged in
2. Login with:
   - Username: `admin`
   - Password: `admin123`

#### Step 2: Access User Management
1. Click **Users** in the navigation menu
2. View the list of current users

#### Step 3: Create New User
1. Click **➕ Create New User**
2. Fill in the form:
   - **Username:** bwilson
   - **Full Name:** Bob Wilson
   - **Email:** bob.wilson@csirt.company.com
   - **Role:** analyst2
   - **Password:** demo123
3. Click **Create User**

#### Step 4: View User Details
1. Click on the new user card
2. View assigned items (initially 0)
3. View user information

#### Step 5: Edit User (Optional)
1. Click **✏️ Edit User**
2. Update any information
3. Click **Save Changes**

**✅ Tutorial 3 Complete!** You've created and managed user accounts.

---

## 📋 CIM - Case Management

### Overview
CIM (Case/Internal Management) handles security incident reports from internal users and external parties.

### Key Features
- ✅ Create cases manually
- ✅ Assign cases to analysts
- ✅ Send emails to reporters
- ✅ Track correspondence timeline
- ✅ Escalate to incidents
- ✅ Update case status

### Case Lifecycle

```
NEW → OPEN → AWAITING_REPORTER ↔ AWAITING_ANALYST → RESOLVED → CLOSED
                                  ↓
                          ESCALATED_TO_INC
```

### Creating a Case

1. **Navigate to CIM:** Click **CIM** in menu
2. **Open Form:** Click **➕ Create New Case**
3. **Fill Details:**
   - Reporter information (name, email)
   - Subject and description
   - Priority (Low, Medium, High)
   - Assign to analyst (optional)
4. **Submit:** Click **Create Case**

### Managing Cases

**View Case List:**
- Dashboard shows all cases with status badges
- Color-coded status indicators
- Quick overview of reporter and subject

**Case Detail Page:**
- Full case information
- Correspondence timeline
- Status management
- Assignment controls
- Action buttons (Send Email, Escalate, etc.)

**Sending Emails:**
1. Open case detail
2. Click **📧 Send Email**
3. Compose message
4. Click **Send**
5. Email added to timeline

**Updating Status:**
- Click status buttons (e.g., **✅ Mark Reviewed**)
- Status updates immediately
- Reflected in dashboard

**Escalating to Incident:**
1. Click **⬆️ Escalate to Incident**
2. Choose:
   - **Create New Incident:** Start new coordination
   - **Link to Existing:** Add to ongoing incident
3. Fill details if creating new
4. Click **Escalate**

### Assignment Management

**Assign During Creation:**
- Select user from "Assign To" dropdown
- Case is assigned immediately on creation

**Change Assignment:**
1. Click **✏️** button next to assigned user
2. Select new user or "Unassigned"
3. Click **Assign**
4. Display updates in real-time

---

## 🎯 INC - Incident Coordination

### Overview
INC (Incident Coordination) manages security incidents that require coordination across multiple cases or teams.

### Key Features
- ✅ Create incidents from cases
- ✅ Link multiple CIM cases
- ✅ Unified timeline across cases
- ✅ Bulk actions (email all reporters)
- ✅ Create INV investigations
- ✅ Assign incidents to coordinators

### Incident Management

**Creating from Case:**
1. Open CIM case detail
2. Click **⬆️ Escalate to Incident**
3. Select **Create New Incident**
4. Fill incident details
5. Assign coordinator
6. Click **Escalate**

**Incident Detail Page:**
- Incident information
- Linked CIM cases (cards)
- Linked INV investigations (cards)
- Unified timeline
- Quick action buttons

**Linking Additional Cases:**
1. Open any CIM case
2. Click **⬆️ Escalate to Incident**
3. Select **Link to Existing Incident**
4. Choose incident from dropdown
5. Click **Escalate**

**Bulk Reply to Cases:**
1. Open incident detail
2. Click **📧 Bulk Reply to Cases**
3. **Step 1:** Select cases (checkboxes)
4. **Step 2:** Compose message
   - Use templates or write custom message
   - Preview shows recipient count
5. Click **Send to X Cases**
6. All reporters receive email simultaneously

**Creating Investigation:**
1. Click **🎯 Create INV Action**
2. Fill investigation details:
   - Action type (takedown, suspension, coordination)
   - Target asset (domain, IP, etc.)
   - Provider information
   - Assign analyst
3. Click **Create Investigation**
4. Investigation linked automatically

**Timeline Features:**
- Shows all events from linked cases
- Color-coded by source (CIM, INC, INV)
- Includes timestamps and actors
- Bulk action tracking with IDs

---

## 🔍 INV - External Investigations

### Overview
INV (Investigation/External Communications) manages communications with external parties like hosting providers, registrars, and other CSIRTs.

### Key Features
- ✅ Track abuse reports and takedown requests
- ✅ Communicate with providers
- ✅ Provider performance metrics
- ✅ Link to incidents
- ✅ Assign investigators

### Investigation Types

1. **Abuse Report / Takedown**
   - Request removal of malicious content
   - Domain/IP takedowns
   - Account suspensions

2. **Domain Suspension**
   - Request domain registrar action
   - Suspend malicious domains

3. **CSIRT Coordination**
   - Communicate with other security teams
   - Share threat intelligence

### Creating Investigation

**From Incident:**
1. Open incident detail
2. Click **🎯 Create INV Action**
3. Fill details:
   - Action type
   - Title and description
   - Target asset (domain/IP)
   - Provider name and contact
   - Assign investigator
4. Click **Create Investigation**

**Investigation Detail Page:**
- Investigation information
- Target details
- Provider information with metrics:
  - Average response time
  - Success rate
  - Past actions count
- Communication timeline
- Action buttons

**Sending Initial Request:**
1. Click **📧 Send Initial Request**
2. Confirm sending
3. Email sent to provider
4. Status changes to "Sent"
5. Correspondence recorded

**Follow-up Communications:**
1. Click **📧 Send Follow-up**
2. Enter follow-up message
3. Submit
4. Added to timeline

**Provider Metrics:**
- Shows historical performance
- Helps assess response expectations
- Tracks success rates

---

## 👤 User Management

### Viewing Users

**User List Page:**
- Card-based layout
- Shows active users
- Color-coded by role
- Quick stats (assigned items)

**User Detail Page:**
- Full user information
- Assigned items count:
  - CIM cases
  - INC incidents
  - INV investigations
- User statistics
- Management actions

### Creating Users (Admin Only)

1. Go to **Users** page
2. Click **➕ Create New User**
3. Fill form:
   - Username (unique)
   - Full name
   - Email
   - Role (analyst1, analyst2, analyst3, admin)
   - Password
4. Click **Create User**

### Editing Users (Admin Only)

1. Open user detail page
2. Click **✏️ Edit User**
3. Update information
4. Click **Save Changes**

### Deactivating Users (Admin Only)

1. Open user detail page
2. Click **🚫 Deactivate User**
3. Confirm action
4. User deactivated (can be reactivated later)

### Password Management

**Admin Reset Password:**
1. Open user detail page
2. Click **🔑 Reset Password**
3. Enter new password
4. Click **Reset Password**

**User Change Own Password:**
1. Login to account
2. Go to profile/settings
3. Click **Change Password**
4. Enter current and new password
5. Click **Update Password**

---

## 🎯 Assignment Features

### Overview
Assignment features allow distributing work across team members and tracking workload.

### Assigning During Creation

**CIM Cases:**
1. Create new case form
2. Select user from "Assign To" dropdown
3. Create case → Assigned immediately

**INC Incidents:**
1. Escalate case to incident
2. Select user from "Assign To" dropdown
3. Create incident → Assigned immediately

**INV Investigations:**
1. Create INV action form
2. Select user from "Assign To" dropdown
3. Create investigation → Assigned immediately

### Changing Assignment

**Quick Change via Edit Button:**
1. Open item detail page (CIM/INC/INV)
2. Find "Assigned To: [User Name]" in header
3. Click **✏️** button
4. Modal opens with user dropdown
5. Current assignee is pre-selected
6. Select new user or "-- Unassigned --"
7. Click **Assign**
8. Display updates immediately (no page reload)

**Assignment Modal Features:**
- Shows all active users
- Displays full name and role
- Pre-selects current assignee
- Option to unassign
- Real-time update
- Success confirmation

### Viewing Assignments

**User Detail Page:**
- Shows count of assigned items
- Lists all assigned:
  - CIM cases (with status)
  - INC incidents (with severity)
  - INV investigations (with status)
- Click any item to open detail

**Dashboard Views:**
- Each app dashboard shows assigned user
- Filter/sort by assignee (future feature)

### Unassigning Items

1. Open item detail
2. Click **✏️** assignment button
3. Select **"-- Unassigned --"** from dropdown
4. Click **Assign**
5. Item now unassigned (available in pool)

### Assignment Workflows

**Scenario 1: New Case Comes In**
```
Reporter submits → Admin/Analyst creates case
                 → Assigns to available analyst
                 → Analyst receives assignment
                 → Works on case
```

**Scenario 2: Workload Balancing**
```
Analyst A overloaded → Admin views assignments
                     → Reassigns cases to Analyst B
                     → Analyst B notified
                     → Balance restored
```

**Scenario 3: Escalation**
```
Case escalated to incident → Incident assigned to coordinator
                           → Coordinator creates INV actions
                           → INV actions assigned to specialists
                           → Coordinated response
```

---

## 💡 Tips & Best Practices

### General Tips

1. **Always assign items** - Ensures accountability
2. **Use meaningful subjects** - Makes searching easier
3. **Update status regularly** - Keeps dashboard accurate
4. **Use bulk actions** - Saves time on incident coordination
5. **Check assignments daily** - Stay on top of workload

### Case Management Tips

- Respond to reporters promptly
- Document all communications
- Update case status as you work
- Escalate when multiple related cases appear
- Use consistent email templates

### Incident Coordination Tips

- Link all related cases early
- Use bulk reply for status updates
- Create investigations proactively
- Monitor timeline for updates
- Keep incident commander assigned

### Investigation Tips

- Research provider before submitting
- Include all evidence in initial request
- Follow up if no response in 48 hours
- Document provider performance
- Update incident timeline with results

### User Management Tips (Admin)

- Assign roles based on experience
- Distribute workload evenly
- Monitor user assignments regularly
- Deactivate users who leave
- Reset passwords when requested

---

## 🔧 Troubleshooting

### Login Issues

**Problem:** Can't login with credentials
- **Solution:** Check username/password carefully
- **Solution:** Ensure caps lock is off
- **Solution:** Try demo users: `jdoe` / `demo123`
- **Solution:** Contact admin for password reset

### Assignment Issues

**Problem:** User not appearing in dropdown
- **Solution:** User may be deactivated
- **Solution:** Check Users page for status
- **Solution:** Admin can reactivate if needed

**Problem:** Assignment not updating
- **Solution:** Refresh the page
- **Solution:** Check browser console for errors
- **Solution:** Try different browser

### Email Issues

**Problem:** Emails not showing in timeline
- **Solution:** This is demo mode - emails are simulated
- **Solution:** Check that success message appeared
- **Solution:** Refresh page to see timeline

---

## 📞 Support & Help

### Getting Help

- Review this guide for step-by-step instructions
- Check the documentation in `/csirt_demo/` directory
- Review session summaries for recent changes
- Contact admin for user account issues

### Demo Data

To reset all data and start fresh:

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 demo_data.py
```

This will:
- Clear all existing data
- Create 4 demo users
- Generate 10 sample CIM cases
- Create 1 sample incident
- Create 1 sample investigation
- Add 3 provider contacts

---

## 📚 Additional Resources

### Documentation Files

Located in: `/Users/petersprajc/razvoj3/SE/csirt_demo/`

- `README.md` - Application overview
- `USER_IMPLEMENTATION_PROGRESS.md` - Feature development status
- `SESSION_SUMMARY_2025-10-09.md` - Latest changes
- `PHASE5_IMPLEMENTATION_SUMMARY.md` - Assignment features
- Various `PHASE*_COMPLETE.md` - Detailed feature docs

### Architecture Documentation

Located in: `/Users/petersprajc/razvoj3/SE/`

- `01_SYSTEM_ARCHITECTURE_OVERVIEW.md`
- `02_CIM_APP_DETAILED_DOCUMENTATION.md`
- `03_INC_APP_DETAILED_DOCUMENTATION.md`
- `04_INV_APP_DETAILED_DOCUMENTATION.md`

---

## ✅ Quick Reference

### Default Login Credentials

```
Admin:    admin / admin123
Analyst:  jdoe / demo123
Analyst:  asmith / demo123
Analyst:  mjohnson / demo123
```

### Application URLs

```
Main App:     http://localhost:5002
Login:        http://localhost:5002/login
CIM:          http://localhost:5002/cim
INC:          http://localhost:5002/inc
INV:          http://localhost:5002/inv
Users:        http://localhost:5002/users
```

### Starting the App

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```

### Regenerating Demo Data

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 demo_data.py
```

---

**User Guide Version:** 1.2  
**Last Updated:** 2025-10-09  
**Status:** Complete & Ready for Use 🚀
