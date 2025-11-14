# Version 1.1 Testing Guide

## Quick Start Testing

### Prerequisites
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo
python3 app.py
```

Access the application at: `http://localhost:5002`

---

## Test Scenario 1: Create INV from INC (15 minutes)

### Setup
1. Navigate to INC dashboard: `http://localhost:5002/inc`
2. Click on any existing incident (e.g., INC-2025-0001)

### Test Steps

**1. Open Create INV Modal**
- Click "🎯 Create INV Action" button
- ✅ Modal should open with form

**2. Fill Form with Valid Data**
```
Action Type: Abuse Report / Takedown
Title: Test Takedown for INC-2025-0001
Target Asset: test-malicious.com
Provider Name: CloudFlare
Provider Contact: abuse@cloudflare.com
Description: Test investigation from incident
```
- Click "Create Investigation"
- ✅ Should show success alert with new INV number
- ✅ Should redirect to new INV detail page

**3. Verify Creation**
- Check INV detail page loads correctly
- Navigate back to INC detail page
- ✅ New INV should appear in "Linked INV Actions" section
- ✅ Timeline should show "Investigation INV-2025-XXXXX created" entry

**4. Test Validation**
- Open modal again
- Leave "Target Asset" empty
- Try to submit
- ✅ Should show validation error (required field)

---

## Test Scenario 2: Bulk Reply - Happy Path (20 minutes)

### Setup
1. Ensure incident has at least 3-5 linked CIM cases
2. If not, use demo data or manually link cases

### Test Steps

**1. Open Bulk Reply Modal**
- Click "📧 Bulk Reply to Cases" button
- ✅ Modal opens showing Step 1
- ✅ Case list loads automatically

**2. Case Selection**
- ✅ All cases should be displayed with checkboxes
- ✅ Each case shows: CIM number, subject, reporter, status
- Click on a case checkbox
- ✅ Case should highlight (blue background)
- ✅ Selection count should update

**3. Select All / Select None**
- Click "Select All"
- ✅ All checkboxes should be checked
- ✅ All cases should be highlighted
- ✅ Count shows total number
- Click "Select None"
- ✅ All checkboxes unchecked
- ✅ Count shows 0

**4. Select Subset**
- Manually select 3 cases
- ✅ Count shows "3 selected"
- Click "Next: Compose Message"
- ✅ Should move to Step 2

**5. Message Composition**
- ✅ Subject field pre-filled with "Update from CSIRT Team"
- ✅ Template dropdown available
- Select template: "Status Update"
- ✅ Message body should populate with template text
- Modify message text
- ✅ Preview section should update in real-time
- ✅ "Send to 3 Cases" button shows correct count

**6. Back Navigation**
- Click "← Back to Selection"
- ✅ Returns to Step 1
- ✅ Selected cases remain selected
- ✅ Count still shows 3

**7. Execute Bulk Reply**
- Click "Next: Compose Message" again
- Click "Send to 3 Cases"
- ✅ Confirmation dialog appears
- Confirm
- ✅ Success alert shows:
  - Bulk Reply ID
  - Success count
  - Total sent
- ✅ Page reloads automatically

**8. Verify Results**
- Check INC timeline
- ✅ New entry: "Bulk reply sent to 3 cases"
- ✅ Entry shows bulk_reply_id
- Navigate to one of the affected CIM cases
- ✅ New correspondence entry in CIM
- ✅ Correspondence shows message sent
- ✅ Case status updated to "awaiting_reporter"

---

## Test Scenario 3: Bulk Reply - Edge Cases (15 minutes)

### Test 3.1: No Cases Available
1. Create a new INC with no linked CIM cases
2. Click "📧 Bulk Reply to Cases"
3. ✅ Should show "No cases available for bulk reply"

### Test 3.2: Empty Message
1. Select cases
2. Proceed to Step 2
3. Clear message body
4. Try to send
5. ✅ Should show "Please enter a message" alert

### Test 3.3: No Cases Selected
1. Open bulk reply modal
2. Ensure no cases selected (click "Select None")
3. Try to click "Next: Compose Message"
4. ✅ Should show "Please select at least one case" alert

### Test 3.4: All Cases Closed
1. If possible, test with incident where all linked cases are closed/resolved
2. ✅ These cases should not appear in selection list

---

## Test Scenario 4: Template Functionality (10 minutes)

### Test Each Template

**Template 1: Status Update**
1. Open bulk reply modal
2. Select cases
3. Proceed to Step 2
4. Select "Status Update" template
5. ✅ Message should populate with status update text
6. ✅ Contains: greeting, progress update, closing

**Template 2: Request Info**
1. Select "Request Additional Information" template
2. ✅ Message should populate with info request text
3. ✅ Contains: bullets for requested info

**Template 3: Resolution**
1. Select "Resolution Notice" template
2. ✅ Message should populate with resolution text
3. ✅ Contains: resolution confirmation, thanks

---

## Test Scenario 5: UI/UX Validation (10 minutes)

### Visual Checks

**Modal Appearance**
- ✅ Modals center on screen
- ✅ Overlay darkens background
- ✅ Close button (X) visible and works
- ✅ Click outside modal closes it

**Responsive Elements**
- ✅ Case checkboxes change appearance on hover
- ✅ Selected cases have distinct styling
- ✅ Buttons have hover effects
- ✅ Forms are readable and well-spaced

**Timeline Display**
- ✅ Bulk operation entries are distinct
- ✅ Icons show correctly (📧, 🎯, etc.)
- ✅ Timestamps are formatted correctly
- ✅ bulk_reply_id is displayed as link/reference

---

## Test Scenario 6: API Validation (15 minutes)

### Using Browser DevTools

**Test Create INV API**
```javascript
// In browser console while on INC detail page
fetch('/api/inc/INC-2025-0001/create-inv', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        action_type: 'abuse_report_takedown',
        title: 'API Test Investigation',
        target_asset: 'api-test.com',
        provider_name: 'TestProvider',
        provider_contact: 'test@provider.com',
        analyst: 'API Test'
    })
})
.then(r => r.json())
.then(data => console.log(data));
```
- ✅ Should return success with new INV number

**Test Prepare Bulk Reply API**
```javascript
fetch('/api/inc/INC-2025-0001/prepare-bulk-reply')
.then(r => r.json())
.then(data => console.log(data));
```
- ✅ Should return list of cases
- ✅ Each case has all required fields

**Test Execute Bulk Reply API**
```javascript
fetch('/api/inc/INC-2025-0001/execute-bulk-reply', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        selected_cases: ['CIM-2025-00001', 'CIM-2025-00002'],
        message_subject: 'API Test Message',
        message_body: 'This is a test message from API',
        analyst: 'API Test'
    })
})
.then(r => r.json())
.then(data => console.log(data));
```
- ✅ Should return success with bulk_reply_id
- ✅ Should show results array

---

## Test Scenario 7: Database Verification (10 minutes)

### Check New Fields

**CIMCorrespondence Table**
```python
# In Python shell or debug
from models import db, CIMCorrespondence

# Check for bulk reply records
bulk_replies = CIMCorrespondence.query.filter_by(is_bulk_reply=True).all()
for reply in bulk_replies:
    print(f"{reply.cim_number}: {reply.bulk_reply_id}")
```
- ✅ Records should have bulk_reply_id
- ✅ is_bulk_reply should be True

**INCTimeline Table**
```python
from models import db, INCTimeline

# Check for bulk action entries
bulk_actions = INCTimeline.query.filter(
    INCTimeline.bulk_action_type != None
).all()
for action in bulk_actions:
    print(f"{action.description}: {action.affected_cases_count} cases")
```
- ✅ Entries should have bulk_action_type
- ✅ bulk_reply_id should match CIMCorrespondence
- ✅ affected_cases_count should be correct

---

## Test Scenario 8: Integration Testing (20 minutes)

### Full Workflow Test

**Scenario:** Incident Investigation → Create INV → Bulk Update to Reporters

1. **Start:** Navigate to existing incident (INC-2025-0001)
2. **Action:** Create INV investigation for malicious domain
3. **Verify:** INV created and linked
4. **Action:** Send bulk reply to all linked CIM cases
5. **Message:** "We have initiated takedown actions"
6. **Verify:** 
   - All cases receive correspondence
   - Timeline shows both INV creation and bulk reply
   - bulk_reply_id is unique
   - All case statuses updated

**Expected Timeline Entries:**
```
[Latest]
📧 Bulk reply sent to 5 cases
   By: Manual
   🔗 Bulk Reply ID: BULK-20251008...

🎯 Investigation INV-2025-00234 created
   By: Manual

[Earlier entries...]
```

---

## Performance Testing (Optional)

### Bulk Reply with Many Cases

**Setup:** Create or link 20+ CIM cases to an incident

**Test:**
1. Select all cases for bulk reply
2. Send message
3. **Measure:**
   - Time to load case selection (should be < 2 seconds)
   - Time to execute bulk send (should be < 5 seconds for 20 cases)
   - Memory usage stable
   - No browser freezing

---

## Regression Testing

### Ensure Existing Features Still Work

- [ ] CIM case creation still works
- [ ] INC incident creation still works
- [ ] Manual linking CIM to INC works
- [ ] Single email sending from CIM works
- [ ] INV correspondence works
- [ ] Timeline display for existing entries works

---

## Test Results Template

```markdown
## Test Results - Version 1.1

**Tester:** [Name]
**Date:** [Date]
**Environment:** Local Dev / Staging / Production

### Scenario 1: Create INV from INC
- [ ] PASS / [ ] FAIL - Modal opens correctly
- [ ] PASS / [ ] FAIL - Form validation works
- [ ] PASS / [ ] FAIL - INV created successfully
- [ ] PASS / [ ] FAIL - Linking established
- [ ] PASS / [ ] FAIL - Timeline updated
**Notes:** 

### Scenario 2: Bulk Reply Happy Path
- [ ] PASS / [ ] FAIL - Case selection works
- [ ] PASS / [ ] FAIL - Select all/none works
- [ ] PASS / [ ] FAIL - Message composition works
- [ ] PASS / [ ] FAIL - Templates load correctly
- [ ] PASS / [ ] FAIL - Bulk send successful
- [ ] PASS / [ ] FAIL - Correspondence created
**Notes:**

### Scenario 3: Edge Cases
- [ ] PASS / [ ] FAIL - No cases handling
- [ ] PASS / [ ] FAIL - Empty message validation
- [ ] PASS / [ ] FAIL - No selection validation
**Notes:**

### Overall Assessment
**Status:** ✅ Ready for Production / ⚠️ Minor Issues / ❌ Major Issues Found
**Issues Found:** [List any issues]
**Recommendations:** [Any recommendations]
```

---

## Debugging Tips

### If INV Creation Fails
1. Check browser console for errors
2. Verify incident exists
3. Check provider fields are filled
4. Review server logs for database errors

### If Bulk Reply Fails
1. Check if cases are properly linked to incident
2. Verify cases are not closed
3. Check email_sim module is working
4. Review network tab in DevTools

### If Timeline Doesn't Update
1. Hard refresh page (Ctrl+F5 / Cmd+Shift+R)
2. Check if database commit succeeded
3. Verify timeline query in backend

---

## Success Criteria

Version 1.1 is ready for production when:

- ✅ All 8 test scenarios pass
- ✅ No critical bugs found
- ✅ Performance acceptable (< 5 seconds for bulk operations)
- ✅ UI is responsive and intuitive
- ✅ Data integrity verified in database
- ✅ Regression tests pass
- ✅ Documentation complete

---

**End of Testing Guide**
