#!/usr/bin/env python3
"""
Fix existing escalated_to_inc cases to use new open/in_progress status
v1.7.9 cleanup script
"""

from app import app, db
from models import CIMCase, CIMStateHistory
from datetime import datetime

def fix_escalated_cases():
    """Update all escalated_to_inc cases to open/in_progress"""
    
    with app.app_context():
        # Find all cases with old escalated_to_inc status
        escalated_cases = CIMCase.query.filter_by(status='escalated_to_inc').all()
        
        if not escalated_cases:
            print("✅ No cases with 'escalated_to_inc' status found. Already clean!")
            return
        
        print(f"📋 Found {len(escalated_cases)} cases to update...")
        
        updated_count = 0
        for case in escalated_cases:
            try:
                previous_status = case.status
                previous_substatus = case.substatus
                now = datetime.utcnow()
                
                # Update to new status/substatus
                case.status = 'open'
                case.substatus = 'in_progress'
                case.status_changed_at = now
                case.substatus_changed_at = now
                case.status_changed_by = 'system'
                
                # Add state history record
                history = CIMStateHistory(
                    cim_number=case.cim_number,
                    previous_state=previous_status,
                    new_state='open',
                    previous_substatus=previous_substatus,
                    new_substatus='in_progress',
                    changed_by='system',
                    changed_at=now,
                    transition_type='automatic',
                    trigger='status_migration_v1.7.9',
                    reason_comment=f'Migrated from escalated_to_inc to open/in_progress (linked to {case.linked_inc})'
                )
                db.session.add(history)
                
                updated_count += 1
                print(f"   ✓ Updated {case.cim_number} → OPEN/in_progress (linked to {case.linked_inc})")
                
            except Exception as e:
                print(f"   ✗ Error updating {case.cim_number}: {e}")
        
        # Commit all changes
        db.session.commit()
        print(f"\n✅ Successfully updated {updated_count} cases!")
        print(f"   All cases now show: OPEN / in_progress")
        print(f"   Links to incidents preserved via linked_inc field")

if __name__ == '__main__':
    print("="*60)
    print("v1.7.9 - Fix Escalated Cases")
    print("="*60)
    fix_escalated_cases()
    print("="*60)
    print("Done! Restart your Flask server to see changes.")
    print("="*60)
