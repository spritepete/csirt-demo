# CSIRT Demo - Quick Tutorial
**Get Started in 10 Minutes!**

---

## 🚀 Step 1: Start the Application (30 seconds)

```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```

Open browser: **http://localhost:5002**

---

## 🔑 Step 2: Login (30 seconds)

**Use these credentials:**
- Username: `jdoe`
- Password: `demo123`

Click **Login**

---

## 📋 Step 3: Create Your First Case (2 minutes)

1. Click **CIM** in the navigation menu
2. Click **➕ Create New Case** button
3. Fill in:
   ```
   Reporter Name: John Smith
   Reporter Email: john.smith@example.com
   Subject: Suspicious email received
   Description: User received phishing email
   Priority: High
   Assign To: John Doe (yourself)
   ```
4. Click **Create Case**

**✅ Success!** You've created case CIM-2025-00011

---

## 📧 Step 4: Send Email to Reporter (1 minute)

1. Click **📧 Send Email** button
2. Type a message:
   ```
   Thank you for reporting this. We are investigating and will update you soon.
   ```
3. Click **Send**

**✅ Email sent!** Check the correspondence timeline

---

## ⬆️ Step 5: Escalate to Incident (2 minutes)

1. Click **⬆️ Escalate to Incident** button
2. Fill in:
   ```
   Incident Title: Phishing campaign investigation
   Severity: High
   Assign To: Alice Smith
   ```
3. Click **Escalate**

**✅ Incident created!** View INC-2025-0002

---

## 🔄 Step 6: Link Another Case (1 minute)

1. Click **CIM** to go back to case list
2. Open a different case (e.g., CIM-2025-00001)
3. Click **⬆️ Escalate to Incident**
4. Select **Link to Existing Incident**
5. Choose "INC-2025-0002" from dropdown
6. Click **Escalate**

**✅ Cases linked!** Both cases now coordinated under one incident

---

## 📨 Step 7: Bulk Reply (2 minutes)

1. Go to incident detail page (INC-2025-0002)
2. Click **📧 Bulk Reply to Cases**
3. **Select cases:** Check both linked cases
4. Click **Next: Compose Message →**
5. **Select template:** Choose "Status Update"
6. Click **Send to 2 Cases**
7. Confirm

**✅ Bulk emails sent!** All reporters notified at once

---

## 🎯 Step 8: Create Investigation (1 minute)

1. On incident page, click **🎯 Create INV Action**
2. Fill in:
   ```
   Action Type: Abuse Report / Takedown
   Title: Takedown phishing domain
   Target Asset: phishing-site.com
   Provider Name: CloudFlare
   Provider Contact: abuse@cloudflare.com
   Assign To: Mike Johnson
   ```
3. Click **Create Investigation**

**✅ Investigation created!** View INV-2025-00002

---

## 👤 Step 9: Manage Assignments (1 minute)

### Change Case Assignment:
1. Open any case detail page
2. Look for "Assigned To: John Doe"
3. Click the **✏️** button next to it
4. Select different user from dropdown
5. Click **Assign**

**✅ Assignment changed!** Display updates instantly

### View User's Workload:
1. Click **Users** in navigation
2. Click on any user card
3. See all assigned items

---

## 🎉 Congratulations!

You've completed the quick tutorial! You now know how to:

- ✅ Create cases
- ✅ Send emails to reporters
- ✅ Escalate cases to incidents
- ✅ Link multiple cases together
- ✅ Send bulk replies
- ✅ Create investigations
- ✅ Manage user assignments

---

## 📚 What's Next?

### Explore More Features:

**CIM (Case Management):**
- Update case status
- Track correspondence history
- Mark cases as resolved
- View case statistics

**INC (Incident Coordination):**
- Manage incident timeline
- Execute bulk actions
- View linked items
- Track incident progress

**INV (Investigations):**
- Send follow-up emails
- Track provider responses
- View provider metrics
- Monitor investigation status

**User Management (Admin):**
- Create new users
- Edit user information
- Deactivate/reactivate users
- Reset passwords

### Try These Scenarios:

**Scenario A: Team Collaboration**
1. Login as different users
2. Assign cases between team members
3. Work on incidents together
4. Track progress across users

**Scenario B: Full Incident Response**
1. Receive multiple related reports
2. Create cases for each
3. Escalate to single incident
4. Coordinate response
5. Create takedown actions
6. Update all reporters
7. Close incident

**Scenario C: User Management**
1. Login as admin (`admin` / `admin123`)
2. Go to Users page
3. Create new analyst
4. Assign cases to new user
5. Monitor workload distribution

---

## 🔧 Quick Commands

### Start App:
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```

### Reset Demo Data:
```bash
python3 demo_data.py
```

### Stop App:
- Press `CTRL+C` in the terminal

---

## 🔑 Login Credentials Reminder

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | Admin |
| `jdoe` | `demo123` | Analyst |
| `asmith` | `demo123` | Analyst |
| `mjohnson` | `demo123` | Analyst |

---

## 💡 Pro Tips

1. **Use Assignment:** Always assign items to stay organized
2. **Status Updates:** Keep statuses current for accurate dashboards
3. **Bulk Actions:** Save time with bulk replies on incidents
4. **Document Everything:** Use correspondence timeline for audit trail
5. **Escalate Early:** Link related cases as soon as pattern emerges

---

## 📖 Need More Help?

- **Full User Guide:** See `USER_GUIDE.md` for detailed documentation
- **Architecture Docs:** Check `/razvoj3/SE/` for technical details
- **Recent Changes:** See `SESSION_SUMMARY_2025-10-09.md`

---

## 🎯 System Overview

```
┌─────────────────────────────────────────────┐
│         CSIRT Demo Application              │
├─────────────────────────────────────────────┤
│                                             │
│  CIM: Case Management                       │
│  ├─ Create cases from reports               │
│  ├─ Communicate with reporters              │
│  └─ Escalate to incidents                   │
│                                             │
│  INC: Incident Coordination                 │
│  ├─ Manage multiple related cases           │
│  ├─ Coordinate team response                │
│  └─ Create external investigations          │
│                                             │
│  INV: External Investigations               │
│  ├─ Contact providers                       │
│  ├─ Request takedowns                       │
│  └─ Track provider responses                │
│                                             │
│  Users: Team Management                     │
│  ├─ Manage analyst accounts                 │
│  ├─ Assign workload                         │
│  └─ Track performance                       │
│                                             │
└─────────────────────────────────────────────┘
```

---

## ✅ Tutorial Complete!

You're now ready to use the CSIRT Demo Application!

**Remember:**
- Login: http://localhost:5002
- Username: `jdoe` / Password: `demo123`
- Start with CIM for new reports
- Escalate to INC when coordination needed
- Use INV for external communications
- Manage team via Users page (admin only)

**Happy incident responding!** 🚀

---

**Quick Tutorial Version:** 1.0  
**Duration:** ~10 minutes  
**Difficulty:** Beginner-friendly  
**Last Updated:** 2025-10-09
