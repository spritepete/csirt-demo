#!/usr/bin/env python3
"""
Migration: Add bulk operation audit tables for v1.5
Date: October 11, 2025
Purpose: Support CIM bulk selection & actions with persistent tracking.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = 'instance/csirt_demo.db'
BACKUP_PATH = f'instance/csirt_demo_backup_before_v1.5_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'


def backup_database() -> bool:
    """Create a pre-migration backup."""
    print(f"\n📦 Creating backup at {BACKUP_PATH}")

    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found: {DB_PATH}")
        return False

    shutil.copy2(DB_PATH, BACKUP_PATH)
    print("✅ Backup created successfully")
    return True


def table_exists(cursor: sqlite3.Cursor, table_name: str) -> bool:
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    )
    return cursor.fetchone() is not None


def create_bulk_tables() -> bool:
    """Create bulk operation tables if they do not exist."""
    print("\n🔧 Ensuring bulk operation tables exist...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON;")

        if table_exists(cursor, 'cim_bulk_operations'):
            print("   ⚠️  Table cim_bulk_operations already exists, skipping creation.")
        else:
            cursor.execute(
                """
                CREATE TABLE cim_bulk_operations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bulk_id VARCHAR(50) NOT NULL UNIQUE,
                    operation_type VARCHAR(50) NOT NULL,
                    initiated_by VARCHAR(50) NOT NULL,
                    case_count INTEGER NOT NULL DEFAULT 0,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    summary TEXT,
                    result_json JSON,
                    FOREIGN KEY (initiated_by) REFERENCES users(username)
                );
                """
            )
            cursor.execute(
                "CREATE INDEX idx_cim_bulk_operations_bulk_id ON cim_bulk_operations(bulk_id);"
            )
            cursor.execute(
                "CREATE INDEX idx_cim_bulk_operations_operation_type ON cim_bulk_operations(operation_type);"
            )
            print("   ✅ Created cim_bulk_operations table and indexes.")

        if table_exists(cursor, 'cim_bulk_operation_cases'):
            print("   ⚠️  Table cim_bulk_operation_cases already exists, skipping creation.")
        else:
            cursor.execute(
                """
                CREATE TABLE cim_bulk_operation_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bulk_operation_id INTEGER NOT NULL,
                    cim_number VARCHAR(20) NOT NULL,
                    outcome VARCHAR(20) NOT NULL,
                    message TEXT,
                    metadata_json JSON,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (bulk_operation_id) REFERENCES cim_bulk_operations(id) ON DELETE CASCADE
                );
                """
            )
            cursor.execute(
                "CREATE UNIQUE INDEX idx_cim_bulk_operation_cases_unique_case ON cim_bulk_operation_cases(bulk_operation_id, cim_number);"
            )
            cursor.execute(
                "CREATE INDEX idx_cim_bulk_operation_cases_cim ON cim_bulk_operation_cases(cim_number);"
            )
            print("   ✅ Created cim_bulk_operation_cases table and indexes.")

        conn.commit()
        return True

    except sqlite3.Error as exc:
        print(f"   ❌ Error while creating tables: {exc}")
        conn.rollback()
        return False

    finally:
        conn.close()


def verify_tables() -> bool:
    """Verify new tables exist with expected columns."""
    print("\n✅ Verifying new tables...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        required_tables = {
            'cim_bulk_operations': ['id', 'bulk_id', 'operation_type', 'initiated_by', 'case_count', 'created_at', 'status', 'summary', 'result_json'],
            'cim_bulk_operation_cases': ['id', 'bulk_operation_id', 'cim_number', 'outcome', 'message', 'metadata_json', 'updated_at']
        }

        for table, expected_columns in required_tables.items():
            if not table_exists(cursor, table):
                print(f"   ❌ Table missing: {table}")
                return False

            cursor.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]
            missing = [col for col in expected_columns if col not in columns]

            if missing:
                print(f"   ❌ Table {table} missing columns: {', '.join(missing)}")
                return False

            print(f"   ✅ Table {table} verified (columns: {', '.join(columns)})")

        return True

    finally:
        conn.close()


def main() -> bool:
    print("=" * 72)
    print("  CSIRT Platform v1.5 Migration: Bulk Operation Audit Tables")
    print("=" * 72)

    if not backup_database():
        print("\n❌ Backup failed. Migration aborted.")
        return False

    if not create_bulk_tables():
        print("\n❌ Table creation failed. See errors above.")
        print(f"💡 Restore from backup: {BACKUP_PATH}")
        return False

    if not verify_tables():
        print("\n⚠️  Verification failed. Review schema state.")
        return False

    print("\n" + "=" * 72)
    print("✅ Migration completed successfully!")
    print("=" * 72)
    print(f"\n💾 Backup saved at: {BACKUP_PATH}")
    print("\n🎯 Next steps:")
    print("   1. Update SQLAlchemy models (CIMBulkOperation & CIMBulkOperationCase)")
    print("   2. Implement bulk operation endpoints (Phase 2)")
    print("   3. Log per-case outcomes for status tracking")
    print("\n" + "=" * 72)
    return True


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
