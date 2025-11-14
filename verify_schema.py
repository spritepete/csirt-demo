import sqlite3

conn = sqlite3.connect('instance/csirt_demo.db')
cursor = conn.cursor()

# Get table info
cursor.execute("PRAGMA table_info(inc_incidents)")
columns = cursor.fetchall()

print('\n=== INC_INCIDENTS Table Schema ===')
print(f'Total columns: {len(columns)}')
print('\nColumns:')
for row in columns:
    print(f'  {row[1]}: {row[2]} (nullable: {row[3] == 0})')

# Check for v1.7.6 specific columns
v176_columns = ['owner', 'owner_name', 'created_by', 'created_at_timestamp',
                'current_owner', 'current_owner_name', 'last_modified_by', 
                'last_modified_at', 'simple_status']

print('\n=== V1.7.6 Column Verification ===')
existing_columns = [row[1] for row in columns]
for col in v176_columns:
    status = '✓' if col in existing_columns else '✗'
    print(f'{status} {col}')

conn.close()
