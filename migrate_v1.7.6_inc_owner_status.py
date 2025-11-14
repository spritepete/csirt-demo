#!/usr/bin/env python3
"""
Migration Script for v1.7.6: INC Owner & Status Features
=========================================================

Adds owner tracking and simplified status to INC incidents:
- owner, owner_name, created_by, created_at_timestamp (immutable creator)
- current_owner, current_owner_name, last_modified_by, last_modified_at (dynamic)
- simple_status (open/resolved)

Author: System
Date: October 31, 2025
"""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# Configuration
DB_PATH = Path(__file__).parent / 'instance' / 'csirt_demo.db'
BACKUP_SUFFIX = datetime.now().strftime('_%Y%m%d_%H%M%S')

def print_header(text):
    """Print a formatted header"""
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def print_step(step, text):
    """Print a step indicator"""
    print(f"[{step}] {text}")

def verify_database():
    """Verify database exists and is accessible"""
    print_step("✓", f"Checking database: {DB_PATH}")
    
    if not DB_PATH.exists():
        print(f"❌ ERROR: Database not found at {DB_PATH}")
        sys.exit(1)
    
    print(f"✅ Database found ({DB_PATH.stat().st_size / 1024:.1f} KB)")
    return True

def check_existing_columns(conn):
    """Check if columns already exist"""
    print_step("✓", "Checking for existing v1.7.6 columns...")
    
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(inc_incidents)")
    columns = {row[1] for row in cursor.fetchall()}
    
    new_columns = [
        'owner', 'owner_name', 'created_by', 'created_at_timestamp',
        'current_owner', 'current_owner_name', 'last_modified_by', 
        'last_modified_at', 'simple_status'
    ]
    
    existing = [col for col in new_columns if col in columns]
    missing = [col for col in new_columns if col not in columns]
    
    if existing:
        print(f"⚠️  Found existing columns: {', '.join(existing)}")
        print("   Migration may have been partially applied.")
    
    if not missing:
        print("✅ All v1.7.6 columns already exist - no migration needed!")
        return False
    
    print(f"📝 Will add {len(missing)} new columns: {', '.join(missing)}")
    return True

def add_columns(conn):
    """Add new columns to inc_incidents table"""
    print_step("✓", "Adding new columns to inc_incidents table...")
    
    cursor = conn.cursor()
    
    # Define columns to add
    migrations = [
        ("owner", "ALTER TABLE inc_incidents ADD COLUMN owner VARCHAR(50)"),
        ("owner_name", "ALTER TABLE inc_incidents ADD COLUMN owner_name VARCHAR(100)"),
        ("created_by", "ALTER TABLE inc_incidents ADD COLUMN created_by VARCHAR(50)"),
        ("created_at_timestamp", "ALTER TABLE inc_incidents ADD COLUMN created_at_timestamp DATETIME"),
        ("current_owner", "ALTER TABLE inc_incidents ADD COLUMN current_owner VARCHAR(50)"),
        ("current_owner_name", "ALTER TABLE inc_incidents ADD COLUMN current_owner_name VARCHAR(100)"),
        ("last_modified_by", "ALTER TABLE inc_incidents ADD COLUMN last_modified_by VARCHAR(50)"),
        ("last_modified_at", "ALTER TABLE inc_incidents ADD COLUMN last_modified_at DATETIME"),
        ("simple_status", "ALTER TABLE inc_incidents ADD COLUMN simple_status VARCHAR(20) DEFAULT 'open'"),
    ]
    
    success_count = 0
    for col_name, sql in migrations:
        try:
            cursor.execute(sql)
            print(f"  ✅ Added column: {col_name}")
            success_count += 1
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"  ⚠️  Column already exists: {col_name} (skipping)")
            else:
                print(f"  ❌ Error adding {col_name}: {e}")
                raise
    
    conn.commit()
    print(f"\n✅ Successfully added {success_count} columns")
    return success_count

def populate_defaults(conn):
    """Populate default values for existing incidents"""
    print_step("✓", "Populating default values for existing incidents...")
    
    cursor = conn.cursor()
    
    # Check if there are any existing incidents
    cursor.execute("SELECT COUNT(*) FROM inc_incidents")
    count = cursor.fetchone()[0]
    
    if count == 0:
        print("  ℹ️  No existing incidents found - skipping default population")
        return 0
    
    print(f"  📊 Found {count} existing incidents")
    
    # Update simple_status for all incidents (default to 'open')
    cursor.execute("""
        UPDATE inc_incidents 
        SET simple_status = 'open'
        WHERE simple_status IS NULL
    """)
    updated = cursor.rowcount
    print(f"  ✅ Set simple_status='open' for {updated} incidents")
    
    # For existing incidents without owner, set owner from assigned_to if available
    cursor.execute("""
        UPDATE inc_incidents 
        SET owner = assigned_to,
            current_owner = assigned_to,
            created_by = assigned_to,
            last_modified_by = assigned_to
        WHERE owner IS NULL 
        AND assigned_to IS NOT NULL
    """)
    updated = cursor.rowcount
    if updated > 0:
        print(f"  ✅ Initialized ownership from assigned_to for {updated} incidents")
    
    # Get full names for those users
    cursor.execute("""
        UPDATE inc_incidents 
        SET owner_name = (SELECT full_name FROM users WHERE username = inc_incidents.owner),
            current_owner_name = (SELECT full_name FROM users WHERE username = inc_incidents.current_owner)
        WHERE owner IS NOT NULL
    """)
    
    # Set timestamps for existing incidents
    cursor.execute("""
        UPDATE inc_incidents
        SET created_at_timestamp = created_at,
            last_modified_at = updated_at
        WHERE created_at_timestamp IS NULL
    """)
    
    conn.commit()
    print(f"  ✅ Populated timestamps and names")
    return count

def verify_migration(conn):
    """Verify migration was successful"""
    print_step("✓", "Verifying migration results...")
    
    cursor = conn.cursor()
    
    # Check column existence
    cursor.execute("PRAGMA table_info(inc_incidents)")
    columns = {row[1] for row in cursor.fetchall()}
    
    required_columns = [
        'owner', 'owner_name', 'created_by', 'created_at_timestamp',
        'current_owner', 'current_owner_name', 'last_modified_by',
        'last_modified_at', 'simple_status'
    ]
    
    all_present = all(col in columns for col in required_columns)
    
    if all_present:
        print(f"  ✅ All {len(required_columns)} columns verified")
    else:
        missing = [col for col in required_columns if col not in columns]
        print(f"  ❌ Missing columns: {', '.join(missing)}")
        return False
    
    # Check data
    cursor.execute("SELECT COUNT(*) FROM inc_incidents WHERE simple_status IS NOT NULL")
    status_count = cursor.fetchone()[0]
    print(f"  ✅ {status_count} incidents have simple_status set")
    
    cursor.execute("SELECT COUNT(*) FROM inc_incidents WHERE owner IS NOT NULL")
    owner_count = cursor.fetchone()[0]
    if owner_count > 0:
        print(f"  ✅ {owner_count} incidents have owner assigned")
    
    return True

def main():
    """Main migration execution"""
    print_header("v1.7.6 Migration: INC Owner & Status")
    
    try:
        # Step 1: Verify database
        verify_database()
        
        # Step 2: Connect to database
        print_step("✓", "Connecting to database...")
        conn = sqlite3.connect(DB_PATH)
        print("✅ Connected successfully")
        
        # Step 3: Check existing columns
        if not check_existing_columns(conn):
            print("\n✅ Migration not needed - all columns already exist")
            conn.close()
            return 0
        
        # Step 4: Confirm migration
        print("\n" + "="*70)
        response = input("Proceed with migration? (yes/no): ").strip().lower()
        if response != 'yes':
            print("❌ Migration cancelled by user")
            conn.close()
            return 1
        
        # Step 5: Add columns
        added = add_columns(conn)
        
        # Step 6: Populate defaults
        populated = populate_defaults(conn)
        
        # Step 7: Verify migration
        if verify_migration(conn):
            print("\n" + "="*70)
            print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
            print("="*70)
            print("\nNext steps:")
            print("1. Test the application with new fields")
            print("2. Update inc_routes.py with ownership logic")
            print("3. Update templates to display owner/status")
            print("4. Run demo_data_v1_7_6.py for test data")
        else:
            print("\n❌ MIGRATION VERIFICATION FAILED")
            print("Please check the error messages above")
            conn.close()
            return 1
        
        # Close connection
        conn.close()
        return 0
        
    except Exception as e:
        print(f"\n❌ MIGRATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
