# CSIRT Demo App v1.1 - Quick Start Guide

## 🚀 What's New in v1.1?

### 1. Create INV Investigations from Incidents
Quickly create external coordination actions (takedowns, abuse reports) directly from incident detail page.

### 2. Bulk Reply to Multiple CIM Cases
Send coordinated messages to multiple reporters at once with template support.

---

## 📦 Installation & Upgrade

### New Installation
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```
Access: http://localhost:5002

### Upgrading from v1.0
```bash
# Backup first
cp -r csirt_demo csirt_demo_backup_v1.0

# Files will auto-migrate on first run
# No manual database migration needed
```

---

## ⚡ Quick Feature Guide

### Create INV from INC

**When to use:** You need to contact external parties (hosting providers, registrars, other CSIRTs) about incident-related assets.

**Steps:**
1. Go to INC detail page → Click "🎯 Create INV Action"
2. Fill in:
   - Target asset (domain/IP)
   - Provider name and contact
   - Action type (takedown/suspension/coordination)
3. Click "Create Investigation"
4. INV is created and linked automatically

**Example:**
```
Incident: INC-2025-0891 (Phishing campaign)
Malicious domain: phishing.example.com
Provider: CloudFlare

→ Click "Create INV Action"
→ Fill: phishing.example.com, CloudFlare, abuse@cloudflare.com
→ Creates: INV-2025-00234
→ Linked automatically
```

---

### Bulk Reply to CIM Cases

**When to use:** Multiple reporters need the same update/information.

**Steps:**
1. Go to INC detail page → Click "📧 Bulk Reply to Cases"
2. **Step 1:** Select cases
   - Check boxes for cases to include
   - Or click "Select All"
   - See live count of selected cases
3. **Step 2:** Compose message
   - Choose template (Status Update, Request Info, Resolution)
   - Customize message
   - Review preview
4. Click "Send to X Cases"

**Example:**
```
Incident: INC-2025-0891
Linked cases: 12 CIM reports about same phishing

→ Click "Bulk Reply to Cases"
→ Select all 12 cases
→ Choose "Status Update" template
→ Customize: "We've initiated takedown actions..."
→ Send to 12 Cases
→ All reporters receive update
```

---

## 📋 Message Templates

### Template 1: Status Update
Use when: Informing reporters about investigation progress
```
Dear Reporter,

We are writing to update you on the status of your reported 
security incident.

Our team has been actively investigating the issue and we 
have made significant progress...
```

### Template 2: Request Additional Information
Use when: Need more details from reporters
```
Dear Reporter,

Thank you for your report. We are investigating the incident 
and require additional information to proceed.

Could you please provide:
- Additional details about when the incident occurred
- Any relevant screenshots or evidence...
```

### Template 3: Resolution Notice
Use when: Incident is resolved
```
Dear Reporter,

We are pleased to inform you that the security incident you 
reported has been resolved.

Our team has completed the investigation...
```

---

## 🎯 Best Practices

### Creating INV from INC

**✅ DO:**
- Create INV when you need external coordination
- Pre-populate as much info as possible from incident
- Link to primary incident
- Track investigation progress in INV app

**❌ DON'T:**
- Create multiple INVs for same target asset
- Skip provider contact information
- Forget to follow up in INV app

### Bulk Reply

**✅ DO:**
- Review case selection before sending
- Use templates as starting points, customize as needed
- Preview message before sending
- Check success/failure report after sending

**❌ DON'T:**
- Send bulk reply without reviewing recipients
- Use bulk reply for individual/unique situations
- Skip customizing template text
- Send to already-closed cases (they're auto-filtered)

---

## 🔍 Finding Your Work

### Timeline Entries

**INV Creation appears as:**
```
🎯 Investigation INV-2025-00234 created
   By: [Your name]
   [timestamp]
```

**Bulk Reply appears as:**
```
📧 Bulk reply sent to 5 cases
   By: [Your name]
   🔗 Bulk Reply ID: BULK-20251008120000-a1b2c3
   [timestamp]
```

### In CIM Cases

After bulk reply, check any affected CIM case:
- New correspondence entry appears
- Status changes to "awaiting_reporter"
- Message body shows your bulk reply

---

## 🆘 Troubleshooting

### "Create INV Action" button not appearing
- Ensure you're on INC detail page (not INC list page)
- Refresh page (Ctrl+F5 / Cmd+Shift+R)

### "No cases available for bulk reply"
- Incident has no linked CIM cases, or
- All linked cases are already closed/resolved

### Bulk reply sent but some failed
- Check results dialog for specific failures
- Failed cases can be retried individually
- Success count shows how many actually sent

### Modal won't close
- Click X button in top-right
- Click outside modal (on dark overlay)
- Press Escape key

---

## 📚 Documentation

**For detailed information:**

| Document | Purpose | Location |
|----------|---------|----------|
| UPGRADE_SUMMARY_V1.1.md | Overview of all changes | Main summary |
| VERSION_1.1_RELEASE_NOTES.md | Complete feature docs | Release notes |
| TESTING_GUIDE_V1.1.md | Testing procedures | Testing guide |
| UPGRADE_PROGRESS.md | Development tracking | Progress log |

---

## 🎓 Training Checklist

For new users:
- [ ] Read this Quick Start Guide (5 min)
- [ ] Watch demo of INV creation (optional)
- [ ] Watch demo of bulk reply (optional)
- [ ] Try creating test INV
- [ ] Try bulk reply to 2-3 test cases
- [ ] Review message templates
- [ ] Know where to find documentation

For existing users:
- [ ] Review what's new section
- [ ] Try new features in demo/test environment
- [ ] Note location of new buttons
- [ ] Understand when to use bulk reply

---

## 💡 Tips & Tricks

**INV Creation:**
- IOCs from incident are auto-suggested for target asset
- Provider contacts can be saved for reuse
- Created INV inherits incident priority

**Bulk Reply:**
- Use "Select None" then manually pick specific cases for partial send
- Templates are just starting points - always customize
- Preview shows first 200 characters - full message is sent
- Selection count updates live as you check boxes

**Efficiency:**
- Create INV early in incident response
- Use bulk reply for routine status updates
- Check timeline regularly for bulk operation results
- Link new CIM cases to incident to include in future bulk ops

---

## 📞 Getting Help

**Quick Help:**
1. Check this README
2. Review documentation in csirt_demo folder
3. Check browser console for errors
4. Test in demo environment first

**Common Questions:**

Q: Can I edit a bulk reply after sending?
A: No, but you can send a follow-up bulk reply

Q: What happens if one case fails in bulk reply?
A: Others still send successfully. Check results for details.

Q: Can I see all bulk replies I've sent?
A: Yes, check INC timeline for entries with 📧 icon

Q: How do I know if INV was created successfully?
A: Success dialog appears with INV number + redirect to INV page

---

## ✅ Quick Reference

```
CREATE INV: INC detail → 🎯 Create INV Action → Fill form → Create
BULK REPLY: INC detail → 📧 Bulk Reply → Select → Compose → Send
```

**That's it! You're ready to use v1.1 features.**

---

**Version:** 1.1.0  
**Updated:** 2025-10-08  
**For detailed docs:** See other markdown files in this folder
