#!/usr/bin/env python3
"""
Migration: Add analyst tracking to CIM correspondence events
Version: 1.3
Date: 2025-10-09

Adds fields to track which analyst is working on each event:
- working_analyst: Username of analyst working on event
- working_analyst_name: Display name (cached)
- taken_at: Timestamp when event was taken
- work_status: Status (unassigned/working/completed)
"""

import sys
from app import app, db
from models import CIMCorrespondence

def run_migration():
    """Add new columns to cim_correspondence table"""
    
    print("=" * 60)
    print("Migration: Add Analyst Tracking to CIM Events")
    print("=" * 60)
    print()
    
    with app.app_context():
        print("Adding new columns to cim_correspondence table...")
        
        try:
            # Add columns using raw SQL
            with db.engine.connect() as conn:
                # Check if columns already exist
                result = conn.execute(db.text(
                    "PRAGMA table_info(cim_correspondence)"
                ))
                existing_columns = [row[1] for row in result]
                
                columns_to_add = {
                    'working_analyst': 'VARCHAR(50)',
                    'working_analyst_name': 'VARCHAR(100)',
                    'taken_at': 'DATETIME',
                    'work_status': 'VARCHAR(20) DEFAULT "unassigned"'
                }
                
                for col_name, col_type in columns_to_add.items():
                    if col_name in existing_columns:
                        print(f"  ✓ Column '{col_name}' already exists")
                    else:
                        conn.execute(db.text(
                            f"ALTER TABLE cim_correspondence ADD COLUMN {col_name} {col_type}"
                        ))
                        conn.commit()
                        print(f"  ✓ Added column: {col_name}")
                
                # Update all existing rows to have 'unassigned' status
                conn.execute(db.text(
                    "UPDATE cim_correspondence SET work_status = 'unassigned' WHERE work_status IS NULL"
                ))
                conn.commit()
                print(f"  ✓ Set default work_status for existing events")
            
            print()
            print("✓ Migration completed successfully!")
            print()
            
            # Show summary
            result = CIMCorrespondence.query.count()
            print(f"Total events: {result}")
            print(f"All events set to 'unassigned' status")
            print()
            
            return True
            
        except Exception as e:
            print(f"✗ Migration failed: {str(e)}")
            print()
            return False

if __name__ == '__main__':
    success = run_migration()
    sys.exit(0 if success else 1)
