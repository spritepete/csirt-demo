#!/bin/bash
# Backup v1.4 - October 11, 2025

BACKUP_DIR="backups/v1.4_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "Creating v1.4 backup in $BACKUP_DIR..."

# Backup key files
cp app.py "$BACKUP_DIR/"
cp models.py "$BACKUP_DIR/"
cp cim_routes.py "$BACKUP_DIR/"
cp inc_routes.py "$BACKUP_DIR/"
cp inv_routes.py "$BACKUP_DIR/"
cp user_routes.py "$BACKUP_DIR/"
cp email_sim.py "$BACKUP_DIR/"
cp demo_data.py "$BACKUP_DIR/"

# Backup database
cp instance/csirt_demo.db "$BACKUP_DIR/database.db"

# Backup migration scripts
cp migrate_v1.4_add_owner_name.py "$BACKUP_DIR/"
cp check_schema.py "$BACKUP_DIR/"

# Backup templates
cp templates/*.html "$BACKUP_DIR/"

# Create manifest
cat > "$BACKUP_DIR/manifest.txt" << EOF
CSIRT Platform v1.4 Backup
Created: $(date)
Features: Case-level actions (Take/Reject/Steal) + Hide Taken filter

Files backed up:
- app.py
- models.py (added owner_name field)
- cim_routes.py (added case action endpoints)
- inc_routes.py
- inv_routes.py
- user_routes.py
- email_sim.py
- demo_data.py
- database.db
- migrate_v1.4_add_owner_name.py
- check_schema.py
- All templates (cim_app.html updated)

Database changes:
- Added owner_name column to cim_cases table

New API endpoints:
- POST /api/cim/cases/<cim_number>/take
- POST /api/cim/cases/<cim_number>/reject
- POST /api/cim/cases/<cim_number>/steal
- GET /cim?hide_taken=true

Frontend changes:
- Table layout with Owner and Action columns
- Conditional action buttons (Take/Reject/Steal)
- Toast notifications
- Hide Taken Cases filter
- Loading spinners
EOF

echo "✅ Backup created: $BACKUP_DIR"
ls -lh "$BACKUP_DIR/"
