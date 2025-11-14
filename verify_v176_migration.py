#!/usr/bin/env python3
"""Verify v1.7.6 migration status"""
from app import app, db
from models import INCIncident
from sqlalchemy import text

def verify_migration():
    with app.app_context():
        # Check table schema
        with db.engine.connect() as conn:
            result = conn.execute(text('PRAGMA table_info(inc_incidents)'))
            columns = [row[1] for row in result]
        
        new_cols = ['owner', 'owner_name', 'created_by', 'created_at_timestamp',
                    'current_owner', 'current_owner_name', 'last_modified_by', 
                    'last_modified_at', 'simple_status']
        
        print('\n' + '=' * 60)
        print('✓ v1.7.6 Migration Verification')
        print('=' * 60)
        
        all_present = True
        for col in new_cols:
            status = '✓' if col in columns else '✗'
            print(f'{status} {col:25s} - {"PRESENT" if col in columns else "MISSING"}')
            if col not in columns:
                all_present = False
        
        print('=' * 60)
        if all_present:
            print('✅ SUCCESS: All v1.7.6 columns added successfully!')
        else:
            print('❌ FAILURE: Some columns are missing!')
        print('=' * 60 + '\n')
        
        return all_present

if __name__ == '__main__':
    verify_migration()
