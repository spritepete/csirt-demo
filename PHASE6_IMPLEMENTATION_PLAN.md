# Phase 6: User Statistics & Analytics - Implementation Plan

**Phase:** 6 of 7  
**Status:** 🚀 IN PROGRESS  
**Started:** 2025-10-09  
**Estimated Time:** 2-3 hours

---

## 🎯 Phase Objectives

Add comprehensive statistics and analytics to user detail pages, providing insights into:
1. **Workload** - Current assigned items count
2. **History** - Past cases/incidents/investigations
3. **Performance** - Resolution times, response rates
4. **Activity** - Recent actions and timeline

---

## 📋 Implementation Tasks

### Task 6.1: Workload Statistics Dashboard ✅ COMPLETE (30 min)
**Goal:** Display current workload statistics on user detail page

**Subtasks:**
- [x] 6.1.1: Create database query for assigned items count
- [x] 6.1.2: Add workload stats to user detail endpoint
- [x] 6.1.3: Update user_detail.html template with stats cards
- [x] 6.1.4: Enhanced breakdown section with status/priority distribution

**Deliverables:**
- ✅ Stats cards showing total assigned items
- ✅ By type (CIM, INC, INV) with active counts
- ✅ By status (detailed breakdown per app)
- ✅ By priority/severity distribution

**Documentation:** `PHASE6_TASK1_WORKLOAD_COMPLETE.md`
  
---

### Task 6.2: Activity History Timeline (45 min)
**Goal:** Show user's activity history and timeline

**Subtasks:**
- [ ] 6.2.1: Create query for recent assignments
- [ ] 6.2.2: Add timeline data to user detail endpoint
- [ ] 6.2.3: Create timeline UI component
- [ ] 6.2.4: Test timeline display

**Deliverables:**
- Timeline showing:
  - Recent assignments
  - Status changes
  - Completions
  
---

### Task 6.3: Performance Metrics (45 min)
**Goal:** Calculate and display performance indicators

**Subtasks:**
- [ ] 6.3.1: Calculate average resolution times
- [ ] 6.3.2: Calculate response times
- [ ] 6.3.3: Calculate completion rates
- [ ] 6.3.4: Add metrics to user detail page
- [ ] 6.3.5: Test metrics calculations

**Deliverables:**
- Performance cards showing:
  - Average resolution time
  - Cases closed this month
  - Response time
  - Completion rate

---

### Task 6.4: Comparative Analytics (30 min)
**Goal:** Compare user performance with team averages

**Subtasks:**
- [ ] 6.4.1: Calculate team averages
- [ ] 6.4.2: Create comparison view
- [ ] 6.4.3: Add visual indicators (better/worse than average)
- [ ] 6.4.4: Test comparisons

**Deliverables:**
- Comparison section showing:
  - User vs team average resolution time
  - User vs team workload
  - Performance trend indicators

---

## 🗂️ Files to Modify

1. **`user_routes.py`**
   - Add workload calculation function
   - Add history query function
   - Add performance metrics function
   - Update `/users/<username>` endpoint

2. **`templates/user_detail.html`**
   - Add workload statistics section
   - Add activity timeline section
   - Add performance metrics section
   - Add comparison section

3. **`models.py`** (if needed)
   - Add helper methods for statistics
   - Add query optimization if needed

---

## 📊 Database Queries Needed

### Workload Query
```sql
-- Count assigned items by type and status
SELECT 
    'CIM' as type, status, COUNT(*) as count
FROM cim_cases
WHERE assigned_to = :username
GROUP BY status

UNION ALL

SELECT 
    'INC' as type, status, COUNT(*) as count
FROM inc_incidents
WHERE assigned_to = :username
GROUP BY status

UNION ALL

SELECT 
    'INV' as type, status, COUNT(*) as count
FROM inv_investigations
WHERE assigned_to = :username
GROUP BY status
```

### Activity History Query
```sql
-- Get recent assignments (last 30 days)
SELECT created_at, 'Case' as type, cim_number as id, subject, status
FROM cim_cases
WHERE assigned_to = :username AND created_at > date('now', '-30 days')

UNION ALL

SELECT created_at, 'Incident' as type, inc_number as id, title as subject, status
FROM inc_incidents
WHERE assigned_to = :username AND created_at > date('now', '-30 days')

ORDER BY created_at DESC
LIMIT 20
```

### Performance Metrics Query
```sql
-- Calculate average resolution time for closed cases
SELECT 
    AVG(julianday(closed_at) - julianday(created_at)) * 24 as avg_hours,
    COUNT(*) as total_closed
FROM cim_cases
WHERE assigned_to = :username 
AND status = 'closed'
AND closed_at IS NOT NULL
```

---

## 🎨 UI Design

### Workload Statistics Cards
```
┌────────────────────────────────────────────────────┐
│ 📊 Current Workload                                │
├────────────────────────────────────────────────────┤
│  Total Assigned: 15                                │
│  ├─ 📋 CIM Cases: 8 (3 new, 5 in progress)        │
│  ├─ 🚨 INC Incidents: 5 (1 critical, 4 medium)    │
│  └─ 🔍 INV Investigations: 2 (all active)         │
└────────────────────────────────────────────────────┘
```

### Activity Timeline
```
┌────────────────────────────────────────────────────┐
│ 📅 Recent Activity                                 │
├────────────────────────────────────────────────────┤
│  2025-10-09 14:30                                  │
│  ● Assigned to INC-2025-0891 (Critical)           │
│                                                     │
│  2025-10-09 10:15                                  │
│  ✓ Closed CIM-2025-04523                          │
│                                                     │
│  2025-10-08 16:45                                  │
│  ● Assigned to INV-2025-00234                     │
└────────────────────────────────────────────────────┘
```

### Performance Metrics
```
┌────────────────────────────────────────────────────┐
│ 📈 Performance Metrics                             │
├────────────────────────────────────────────────────┤
│  Avg Resolution Time: 4.2 hours                    │
│  Cases Closed (30d): 12                            │
│  Response Time: <1 hour                            │
│  Completion Rate: 92%                              │
└────────────────────────────────────────────────────┘
```

---

## ✅ Testing Plan

### Test 1: Workload Statistics
1. Assign cases/incidents/investigations to user
2. Navigate to user detail page
3. Verify counts are correct
4. Change status of items
5. Refresh and verify counts updated

### Test 2: Activity Timeline
1. Perform various actions (assign, close, etc.)
2. Check user detail page
3. Verify timeline shows recent activities
4. Verify chronological order
5. Check "Load More" if implemented

### Test 3: Performance Metrics
1. Close several cases with timestamps
2. Check user detail page
3. Verify calculations are correct
4. Compare manual calculation with displayed metrics
5. Test with edge cases (no closed cases, very old cases)

### Test 4: Team Comparisons
1. Create multiple users with different workloads
2. View each user's detail page
3. Verify comparisons show correctly
4. Check visual indicators (green/red arrows)
5. Verify percentages are accurate

---

## 🚀 Implementation Order

**Session 1 (Current):**
1. ✅ Task 6.1: Workload Statistics
2. Task 6.2: Activity History

**Session 2 (Next):**
3. Task 6.3: Performance Metrics
4. Task 6.4: Comparative Analytics

---

## 📝 Documentation to Create

1. **PHASE6_TASK1_WORKLOAD_COMPLETE.md** - After Task 6.1
2. **PHASE6_TASK2_HISTORY_COMPLETE.md** - After Task 6.2
3. **PHASE6_TASK3_METRICS_COMPLETE.md** - After Task 6.3
4. **PHASE6_TASK4_COMPARISON_COMPLETE.md** - After Task 6.4
5. **PHASE6_IMPLEMENTATION_SUMMARY.md** - After Phase complete

---

## 💡 Technical Notes

### Performance Considerations
- Use `JOIN` for efficient queries
- Consider adding indexes on `assigned_to` fields
- Cache team averages (update periodically)
- Limit history to recent items (30-90 days)

### Edge Cases to Handle
- Users with no assigned items
- Users with no closed items (can't calculate avg time)
- New users (no history)
- Inactive users (show warning)

### Future Enhancements
- Export statistics to PDF/CSV
- Date range filters
- Graphical charts (Chart.js)
- Email digest of weekly stats
- Leaderboard view

---

**Status:** 🚀 TASK 6.1 IN PROGRESS  
**Next:** Implement workload statistics
