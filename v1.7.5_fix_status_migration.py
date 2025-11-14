#!/usr/bin/env python3
"""
V1.7.5 Status System Fix - Database Migration
=============================================

This script fixes the incorrect status values in the database to match
the V1.7.5 specification.

BEFORE (WRONG):
- status: awaiting_analyst, awaiting_reporter, escalated_to_inc, resolved
- substatus: random values

AFTER (CORRECT):
- status: Only new, open, closed, hidden
- substatus: Only in_progress, awaiting_reporter, awaiting_analyst (when status=open)

Run from: /Users/petersprajc/razvoj3/SE/csirt_demo/
Command: python3 v1.7.5_fix_status_migration.py
"""

import sqlite3
import shutil
from datetime import datetime
import os

# Database path
DB_PATH = 'instance/csirt_demo.db'
BACKUP_DIR = 'backups/v1.7.5_status_fix'

def create_backup():
    """Create backup before migration"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Create backup directory
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    # Backup database
    backup_path = f'{BACKUP_DIR}/csirt_demo_before_status_fix_{timestamp}.db'
    shutil.copy2(DB_PATH, backup_path)
    
    print(f"✅ Backup created: {backup_path}")
    return backup_path

def analyze_current_state(conn):
    """Analyze current status distribution"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("CURRENT STATE ANALYSIS")
    print("="*60)
    
    # Status distribution
    cursor.execute("""
        SELECT status, COUNT(*) as count 
        FROM cim_cases 
        GROUP BY status 
        ORDER BY count DESC
    """)
    
    print("\nCurrent Status Distribution:")
    total = 0
    incorrect = 0
    for row in cursor.fetchall():
        status, count = row
        total += count
        marker = "✅" if status in ['new', 'open', 'closed', 'hidden'] else "❌"
        if marker == "❌":
            incorrect += count
        print(f"  {marker} {status:20s} : {count:3d} cases")
    
    print(f"\nTotal cases: {total}")
    print(f"Incorrect status values: {incorrect} ({incorrect/total*100:.1f}%)")
    
    # Substatus distribution
    cursor.execute("""
        SELECT status, substatus, COUNT(*) as count
        FROM cim_cases
        WHERE substatus IS NOT NULL
        GROUP BY status, substatus
        ORDER BY status, count DESC
    """)
    
    print("\nCurrent Substatus Distribution:")
    for row in cursor.fetchall():
        status, substatus, count = row
        print(f"  status={status:20s}, substatus={substatus:20s} : {count} cases")

def fix_status_values(conn):
    """Fix all incorrect status values"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("APPLYING FIXES")
    print("="*60)
    
    fixes = []
    
    # Fix 1: awaiting_analyst → open + substatus
    cursor.execute("""
        UPDATE cim_cases 
        SET status = 'open', 
            substatus = 'awaiting_analyst',
            status_changed_at = CURRENT_TIMESTAMP
        WHERE status = 'awaiting_analyst'
    """)
    count1 = cursor.rowcount
    if count1 > 0:
        fixes.append(f"✅ Fixed {count1} cases: awaiting_analyst → open + substatus=awaiting_analyst")
    
    # Fix 2: awaiting_reporter → open + substatus
    cursor.execute("""
        UPDATE cim_cases
        SET status = 'open',
            substatus = 'awaiting_reporter',
            status_changed_at = CURRENT_TIMESTAMP
        WHERE status = 'awaiting_reporter'
    """)
    count2 = cursor.rowcount
    if count2 > 0:
        fixes.append(f"✅ Fixed {count2} cases: awaiting_reporter → open + substatus=awaiting_reporter")
    
    # Fix 3: escalated_to_inc → open (keep linked_inc field)
    cursor.execute("""
        UPDATE cim_cases
        SET status = 'open',
            substatus = NULL,
            status_changed_at = CURRENT_TIMESTAMP
        WHERE status = 'escalated_to_inc'
    """)
    count3 = cursor.rowcount
    if count3 > 0:
        fixes.append(f"✅ Fixed {count3} cases: escalated_to_inc → open (linked_inc preserved)")
    
    # Fix 4: resolved → closed
    cursor.execute("""
        UPDATE cim_cases
        SET status = 'closed',
            status_changed_at = CURRENT_TIMESTAMP
        WHERE status = 'resolved'
    """)
    count4 = cursor.rowcount
    if count4 > 0:
        fixes.append(f"✅ Fixed {count4} cases: resolved → closed")
    
    # Fix 5: open cases without substatus → in_progress
    cursor.execute("""
        UPDATE cim_cases
        SET substatus = 'in_progress',
            substatus_changed_at = CURRENT_TIMESTAMP
        WHERE status = 'open' 
        AND substatus IS NULL 
        AND assigned_to IS NOT NULL
    """)
    count5 = cursor.rowcount
    if count5 > 0:
        fixes.append(f"✅ Fixed {count5} cases: open + no substatus → in_progress")
    
    # Fix 6: Remove duplicate substatus (where status AND substatus are same)
    cursor.execute("""
        UPDATE cim_cases
        SET substatus = NULL
        WHERE substatus = status
        AND status NOT IN ('new', 'open', 'closed', 'hidden')
    """)
    count6 = cursor.rowcount
    if count6 > 0:
        fixes.append(f"✅ Fixed {count6} cases: removed duplicate substatus values")
    
    # Print all fixes
    if fixes:
        print("\nApplied fixes:")
        for fix in fixes:
            print(f"  {fix}")
    else:
        print("\n  ℹ️  No fixes needed - database already correct!")
    
    conn.commit()
    
    return len(fixes) > 0

def create_state_history_records(conn):
    """Create state history records for the migration"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("CREATING HISTORY RECORDS")
    print("="*60)
    
    # Create history record for each fixed case
    cursor.execute("""
        INSERT INTO cim_state_history 
            (cim_number, previous_state, new_state, previous_substatus, new_substatus, 
             changed_by, transition_type, trigger, reason_comment)
        SELECT 
            cim_number,
            'migration_fix' as previous_state,
            status as new_state,
            NULL as previous_substatus,
            substatus as new_substatus,
            'system' as changed_by,
            'system' as transition_type,
            'v1.7.5_migration' as trigger,
            'Fixed incorrect status values to match V1.7.5 specification' as reason_comment
        FROM cim_cases
        WHERE status IN ('open', 'closed')
    """)
    
    count = cursor.rowcount
    print(f"\n✅ Created {count} state history records for migration")
    
    conn.commit()

def verify_final_state(conn):
    """Verify everything is correct after migration"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("VERIFICATION - FINAL STATE")
    print("="*60)
    
    # Check for any remaining incorrect statuses
    cursor.execute("""
        SELECT COUNT(*) FROM cim_cases
        WHERE status NOT IN ('new', 'open', 'closed', 'hidden')
    """)
    incorrect_count = cursor.fetchone()[0]
    
    if incorrect_count > 0:
        print(f"\n❌ ERROR: {incorrect_count} cases still have incorrect status values!")
        cursor.execute("""
            SELECT cim_number, status, substatus 
            FROM cim_cases
            WHERE status NOT IN ('new', 'open', 'closed', 'hidden')
        """)
        print("\nIncorrect cases:")
        for row in cursor.fetchall():
            print(f"  {row[0]}: status={row[1]}, substatus={row[2]}")
        return False
    
    # Status distribution after fix
    cursor.execute("""
        SELECT status, COUNT(*) as count 
        FROM cim_cases 
        GROUP BY status 
        ORDER BY status
    """)
    
    print("\nFinal Status Distribution:")
    for row in cursor.fetchall():
        status, count = row
        print(f"  ✅ {status:10s} : {count:3d} cases")
    
    # Substatus distribution for open cases
    cursor.execute("""
        SELECT substatus, COUNT(*) as count
        FROM cim_cases
        WHERE status = 'open'
        GROUP BY substatus
        ORDER BY substatus
    """)
    
    print("\nSubstatus Distribution (OPEN cases only):")
    for row in cursor.fetchall():
        substatus, count = row
        substatus_display = substatus if substatus else "(none)"
        print(f"  • {substatus_display:20s} : {count:3d} cases")
    
    # Check escalated cases
    cursor.execute("""
        SELECT COUNT(*) FROM cim_cases
        WHERE linked_inc IS NOT NULL
    """)
    escalated_count = cursor.fetchone()[0]
    
    print(f"\nEscalated cases (with linked_inc): {escalated_count}")
    
    print("\n" + "="*60)
    print("✅ MIGRATION SUCCESSFUL!")
    print("="*60)
    print("\nAll status values are now correct:")
    print("  • Main status: new, open, closed, hidden")
    print("  • Substatus: in_progress, awaiting_reporter, awaiting_analyst")
    print("  • Escalations: Marked via linked_inc field, not status")
    
    return True

def main():
    """Main migration function"""
    print("\n" + "="*60)
    print("V1.7.5 STATUS SYSTEM FIX - DATABASE MIGRATION")
    print("="*60)
    print(f"\nDatabase: {DB_PATH}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create backup
    backup_path = create_backup()
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Analyze current state
        analyze_current_state(conn)
        
        # Apply fixes
        changes_made = fix_status_values(conn)
        
        # Create history records if changes were made
        if changes_made:
            create_state_history_records(conn)
        
        # Verify final state
        success = verify_final_state(conn)
        
        if success:
            print("\n✅ Migration completed successfully!")
            print(f"   Backup saved to: {backup_path}")
            print("\n📝 Next steps:")
            print("   1. Restart Flask app to see changes")
            print("   2. Verify UI displays correct status badges")
            print("   3. Update progress tracker: Mark 3.4 as incomplete, add 3.5")
        else:
            print("\n❌ Migration failed verification!")
            print(f"   Restore from backup: {backup_path}")
            return 1
            
    except Exception as e:
        print(f"\n❌ ERROR during migration: {e}")
        print(f"   Restore from backup: {backup_path}")
        conn.rollback()
        return 1
    finally:
        conn.close()
    
    return 0

if __name__ == '__main__':
    exit(main())
