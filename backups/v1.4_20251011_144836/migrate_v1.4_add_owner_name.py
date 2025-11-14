#!/usr/bin/env python3
"""
Migration: Add owner_name to CIM Cases for v1.4
Date: October 11, 2025
Purpose: Add quick-display owner name field for case list
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = 'instance/csirt_demo.db'
BACKUP_PATH = f'instance/csirt_demo_backup_before_v1.4_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'

def backup_database():
    """Create a backup before migration"""
    print(f"\n📦 Creating backup: {BACKUP_PATH}")
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found: {DB_PATH}")
        return False
    
    # Copy database file
    import shutil
    shutil.copy2(DB_PATH, BACKUP_PATH)
    print(f"✅ Backup created successfully")
    return True

def check_column_exists(cursor, table_name, column_name):
    """Check if a column exists in a table"""
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]
    return column_name in columns

def add_owner_name_field():
    """Add owner_name field to cim_cases table"""
    print("\n🔧 Adding owner_name field to cim_cases table...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if column already exists
        if check_column_exists(cursor, 'cim_cases', 'owner_name'):
            print("   ⚠️  owner_name column already exists, skipping...")
            return True
        
        # Add the new column
        cursor.execute("""
            ALTER TABLE cim_cases 
            ADD COLUMN owner_name VARCHAR(100)
        """)
        
        print("   ✅ owner_name column added successfully")
        
        # Populate owner_name from existing assigned_to relationships
        print("\n🔄 Populating owner_name from existing assignments...")
        cursor.execute("""
            UPDATE cim_cases 
            SET owner_name = (
                SELECT full_name 
                FROM users 
                WHERE users.username = cim_cases.assigned_to
            )
            WHERE assigned_to IS NOT NULL
        """)
        
        rows_updated = cursor.rowcount
        print(f"   ✅ Updated {rows_updated} cases with owner names")
        
        conn.commit()
        return True
        
    except sqlite3.Error as e:
        print(f"   ❌ Error: {e}")
        conn.rollback()
        return False
        
    finally:
        conn.close()

def verify_migration():
    """Verify the migration was successful"""
    print("\n✅ Verifying migration...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if column exists
    if not check_column_exists(cursor, 'cim_cases', 'owner_name'):
        print("   ❌ owner_name column not found!")
        return False
    
    print("   ✅ owner_name column exists")
    
    # Check some data
    cursor.execute("""
        SELECT cim_number, assigned_to, owner_name 
        FROM cim_cases 
        WHERE assigned_to IS NOT NULL 
        LIMIT 3
    """)
    
    results = cursor.fetchall()
    if results:
        print("\n   📊 Sample data:")
        for row in results:
            print(f"      {row[0]}: assigned_to={row[1]}, owner_name={row[2]}")
    else:
        print("   ℹ️  No assigned cases to verify")
    
    conn.close()
    return True

def main():
    """Run the migration"""
    print("=" * 70)
    print("  CSIRT Platform v1.4 Migration: Add Case Owner Name")
    print("=" * 70)
    
    # Step 1: Backup
    if not backup_database():
        print("\n❌ Backup failed, aborting migration")
        return False
    
    # Step 2: Add field
    if not add_owner_name_field():
        print("\n❌ Migration failed!")
        print(f"💡 You can restore from backup: {BACKUP_PATH}")
        return False
    
    # Step 3: Verify
    if not verify_migration():
        print("\n⚠️  Migration completed but verification failed")
        return False
    
    print("\n" + "=" * 70)
    print("✅ Migration completed successfully!")
    print("=" * 70)
    print(f"\n💾 Backup saved at: {BACKUP_PATH}")
    print("\n🎯 Next steps:")
    print("   1. Test the application")
    print("   2. Proceed with Phase 2: Backend API Development")
    print("\n" + "=" * 70)
    
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
