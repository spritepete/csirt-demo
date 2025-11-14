#!/usr/bin/env python3
"""Check CIM Cases table schema"""

import sqlite3

db_path = '/Users/petersprajc/razvoj3/SE/csirt_demo/instance/csirt_demo.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n=== CIM Cases Table Structure ===\n")
print(f"{'Column Name':<25} {'Type':<15} {'Nullable':<10} {'PK':<5}")
print("-" * 60)

cursor.execute("PRAGMA table_info(cim_cases)")
columns = cursor.fetchall()
for col in columns:
    col_name = col[1]
    col_type = col[2]
    nullable = 'NULL' if col[3] == 0 else 'NOT NULL'
    pk = 'YES' if col[5] > 0 else ''
    print(f"{col_name:<25} {col_type:<15} {nullable:<10} {pk:<5}")

print("\n" + "=" * 60)
print("\n✅ Fields we have for case ownership:")
print("   - assigned_to (FK to users)")
print("   - assignment_date")
print("   - assigned_analyst")

print("\n❌ Fields we need to add:")
print("   - owner_name (for quick display)")

print("\n📋 Note:")
print("   We can reuse 'assigned_to' as owner_id")
print("   We can rename/repurpose 'assignment_date' as taken_at")
print("   Or add new fields to keep them separate")

conn.close()
