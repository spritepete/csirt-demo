# 🔄 Backup & Rollback Scripts - Complete Guide

**Version:** 1.3  
**Created:** October 09, 2025  
**Purpose:** Safe version management and rollback capability

---

## 📦 What You Have

Two powerful scripts for version management:

1. **backup_version.sh** - Creates timestamped backups
2. **rollback_version.sh** - Restores previous versions

---

## 🚀 Quick Start

### Create a Backup (Before Deploying v1.3)
```bash
cd /Users/petersprajc/razvoj3/SE/csirt_demo

# Create backup of current version (v1.2)
./backup_version.sh v1.2
```

### Deploy New Version (v1.3)
```bash
# Stop app (Ctrl+C)

# Run migration
python3 migrate_add_analyst_tracking.py

# Start app
python3 app.py
```

### Rollback (If Problems)
```bash
# See available backups
./rollback_version.sh list

# Rollback to specific backup
./rollback_version.sh v1.2_20251009_143022
```

---

## 📖 Detailed Usage

### 1️⃣ Backup Script

#### Basic Usage
```bash
./backup_version.sh [version_name]
```

#### Examples
```bash
# Backup current state with default name (v1.3)
./backup_version.sh

# Backup with custom version name
./backup_version.sh v1.2

# Backup before major change
./backup_version.sh v1.2_before_analyst_tracking
```

#### What Gets Backed Up
- ✅ Database (instance/csirt_demo.db)
- ✅ Python code files (models.py, *_routes.py, app.py)
- ✅ HTML templates (all templates/*.html files)
- ✅ Manifest file (list of backed up files)
- ✅ Restore instructions

#### Output Example
```
============================================================
  CSIRT Demo - Version Backup Script
============================================================

Backup Version: v1.2
Backup Name: v1.2_20251009_143022

Backing up database...
✓ Database backed up: v1.2_20251009_143022_database.db (1.2M)

Backing up code files...
✓ Backed up: models.py
✓ Backed up: cim_routes.py
✓ Backed up: inc_routes.py
✓ Backed up: inv_routes.py
✓ Backed up: user_routes.py
✓ Backed up: app.py
✓ Backed up: templates/cim_detail.html
✓ Backed up: templates/inc_detail.html
✓ Backed up: templates/inv_detail.html
✓ Backed up: templates/login.html
ℹ Total files backed up: 10

Creating backup manifest...
✓ Manifest created: v1.2_20251009_143022_manifest.txt

Creating restore instructions...
✓ Restore instructions: v1.2_20251009_143022_RESTORE.txt

============================================================
  Backup Complete!
============================================================

Backup Name: v1.2_20251009_143022
Location: backups/

Files Created:
  v1.2_20251009_143022_database.db (1.2M)
  v1.2_20251009_143022_models.py (12K)
  v1.2_20251009_143022_cim_routes.py (8.5K)
  ... [more files]

Total Size: 1.5M

To restore this backup, run:
  ./rollback_version.sh v1.2_20251009_143022
```

---

### 2️⃣ Rollback Script

#### Basic Usage
```bash
./rollback_version.sh [backup_name]
```

#### List Available Backups
```bash
./rollback_version.sh list
```

Output:
```
Available Backups:

[1] v1.2_20251009_143022
    Version: v1.2
    Created: Wed Oct 9 14:30:22 2025
    Size: 1.5M

[2] v1.1_20251008_101520
    Version: v1.1
    Created: Tue Oct 8 10:15:20 2025
    Size: 1.4M
```

#### Restore Specific Backup
```bash
./rollback_version.sh v1.2_20251009_143022
```

Output:
```
============================================================
  CSIRT Demo - Version Rollback Script
============================================================

Validating backup: v1.2_20251009_143022

✓ Found: v1.2_20251009_143022_database.db
✓ Found: v1.2_20251009_143022_models.py
✓ Found: v1.2_20251009_143022_cim_routes.py
✓ Found: v1.2_20251009_143022_app.py

✓ Backup validation passed

Restoring backup: v1.2_20251009_143022

⚠ This will restore the application to a previous version
⚠ Current state will be backed up first

Continue with rollback? (y/N): y

Starting rollback process...

Stopping application...
✓ Application stopped

Creating safety backup of current state...
✓ Current database backed up
✓ Current models.py backed up
ℹ Safety backup created: emergency_backup_20251009_150000
If rollback fails, you can restore using: ./rollback_version.sh emergency_backup_20251009_150000

Restoring database...
✓ Database restored (1.2M)

Restoring code files...
✓ Restored: models.py
✓ Restored: cim_routes.py
✓ Restored: inc_routes.py
✓ Restored: inv_routes.py
✓ Restored: user_routes.py
✓ Restored: app.py
✓ Restored: templates/cim_detail.html
✓ Restored: templates/inc_detail.html
✓ Restored: templates/inv_detail.html
✓ Restored: templates/login.html

ℹ Files restored: 10

Verifying restore...
✓ models.py syntax OK
✓ app.py syntax OK
✓ Database exists (1.2M)
✓ models.py exists
✓ app.py exists
✓ cim_routes.py exists

✓ Verification passed

============================================================
  Rollback Complete!
============================================================

Next Steps:

1. Start the application:
   python3 app.py

2. Test in browser:
   http://localhost:5002

3. Verify functionality:
   - Can you login?
   - Do CIM cases load?
   - Are features working?

If issues persist:
   Check emergency backup: emergency_backup_*

✓ Rollback completed successfully!
```

---

## 🎯 Common Workflows

### Workflow 1: Deploy New Version Safely
```bash
# 1. Create backup BEFORE deploying
./backup_version.sh v1.2

# 2. Deploy new version
python3 migrate_add_analyst_tracking.py
python3 app.py

# 3. Test new version
# Open http://localhost:5002

# 4. If problems, rollback
./rollback_version.sh v1.2_20251009_143022
python3 app.py
```

---

### Workflow 2: Regular Maintenance Backups
```bash
# Weekly backup (every Monday)
./backup_version.sh v1.3_weekly_$(date +%Y%m%d)

# Monthly backup (first of month)
./backup_version.sh v1.3_monthly_$(date +%Y%m)

# Before major changes
./backup_version.sh v1.3_before_feature_X
```

---

### Workflow 3: Testing Different Versions
```bash
# Backup current (v1.3)
./backup_version.sh v1.3_current

# Rollback to test v1.2
./rollback_version.sh v1.2_20251009_143022
python3 app.py
# Test...

# Return to v1.3
./rollback_version.sh v1.3_current
python3 app.py
```

---

### Workflow 4: Emergency Recovery
```bash
# Something went wrong!
# List all backups
./rollback_version.sh list

# Rollback to last known good
./rollback_version.sh v1.2_20251009_143022

# Verify
python3 app.py
```

---

## 📂 Backup Structure

All backups stored in: `backups/`

### Files Created Per Backup
```
backups/
├── v1.2_20251009_143022_database.db          # Database backup
├── v1.2_20251009_143022_models.py            # Code files
├── v1.2_20251009_143022_cim_routes.py
├── v1.2_20251009_143022_inc_routes.py
├── v1.2_20251009_143022_inv_routes.py
├── v1.2_20251009_143022_user_routes.py
├── v1.2_20251009_143022_app.py
├── v1.2_20251009_143022_templates_cim_detail.html
├── v1.2_20251009_143022_templates_inc_detail.html
├── v1.2_20251009_143022_templates_inv_detail.html
├── v1.2_20251009_143022_templates_login.html
├── v1.2_20251009_143022_manifest.txt         # Backup manifest
└── v1.2_20251009_143022_RESTORE.txt          # Restore instructions
```

---

## ⚙️ Advanced Features

### Feature 1: Safety Backups
When rolling back, the script automatically creates an **emergency backup** of your current state before restoring.

If rollback fails:
```bash
./rollback_version.sh emergency_backup_20251009_150000
```

---

### Feature 2: Validation
The rollback script validates:
- ✅ Backup exists and is complete
- ✅ All required files present
- ✅ Python syntax after restore
- ✅ Database file exists

---

### Feature 3: Colored Output
- 🟢 Green = Success
- 🔴 Red = Error
- 🟡 Yellow = Warning/Info
- 🔵 Blue = Processing

---

## 🐛 Troubleshooting

### Problem: "Permission denied"
```bash
# Solution: Make scripts executable
chmod +x backup_version.sh rollback_version.sh
```

---

### Problem: "Backup directory not found"
```bash
# Solution: Directory created automatically on first backup
./backup_version.sh v1.2
```

---

### Problem: "Application is currently running"
```bash
# Solution: Stop app first
# In app terminal: Ctrl+C
# Or: pkill -f 'python.*app.py'

# Then run backup/rollback
./backup_version.sh v1.2
```

---

### Problem: "Database is locked"
```bash
# Solution: Make sure app is stopped
ps aux | grep python.*app.py
kill <PID>

# Then retry
./backup_version.sh v1.2
```

---

### Problem: Backup succeeded but rollback fails
```bash
# Check backup integrity
ls -lh backups/v1.2_*

# Try manual restore
cp backups/v1.2_20251009_143022_database.db instance/csirt_demo.db
cp backups/v1.2_20251009_143022_models.py models.py
# ... etc

python3 app.py
```

---

### Problem: Want to delete old backups
```bash
# List backups with sizes
du -sh backups/*

# Delete specific backup
rm backups/v1.1_20251008_*

# Delete backups older than 30 days
find backups/ -name "*.db" -mtime +30 -delete
```

---

## 📊 Best Practices

### 1. Always Backup Before Major Changes
```bash
# Before deploying new feature
./backup_version.sh v1.2_stable

# Before database migration
./backup_version.sh v1.2_before_migration

# Before configuration changes
./backup_version.sh v1.2_before_config_change
```

---

### 2. Use Descriptive Names
```bash
# Good names
./backup_version.sh v1.2_before_analyst_tracking
./backup_version.sh v1.2_stable_production
./backup_version.sh v1.2_tested_working

# Avoid
./backup_version.sh backup
./backup_version.sh old
./backup_version.sh test
```

---

### 3. Regular Scheduled Backups
```bash
# Add to crontab for weekly backups
0 2 * * 1 cd /Users/petersprajc/razvoj3/SE/csirt_demo && ./backup_version.sh weekly_$(date +%Y%m%d)
```

---

### 4. Test Your Backups
```bash
# Periodically test that backups work
./backup_version.sh test_backup
./rollback_version.sh test_backup
python3 app.py
# Verify app works
./rollback_version.sh <your_current_version>
```

---

### 5. Keep Multiple Generations
Recommend keeping:
- ✅ Last 7 daily backups
- ✅ Last 4 weekly backups
- ✅ Last 3 monthly backups
- ✅ All major version backups

---

## 🔐 Security Notes

### What's Backed Up
- ✅ Database (may contain sensitive data)
- ✅ Source code
- ✅ Configuration

### Recommendations
- 🔒 Restrict access to backup directory: `chmod 700 backups/`
- 🔒 Don't commit backups to Git (add to .gitignore)
- 🔒 Consider encrypting backups for production
- 🔒 Store critical backups off-site

---

## 📝 Script Options

### backup_version.sh
```
Usage: ./backup_version.sh [version_name]

Options:
  version_name    Optional version identifier (default: v1.3)

Examples:
  ./backup_version.sh              # Uses default v1.3
  ./backup_version.sh v1.2         # Custom version name
  ./backup_version.sh stable       # Any name works
```

### rollback_version.sh
```
Usage: ./rollback_version.sh <backup_name|list>

Commands:
  list            Show all available backups
  backup_name     Restore specific backup

Examples:
  ./rollback_version.sh list                     # List backups
  ./rollback_version.sh v1.2_20251009_143022    # Restore specific
```

---

## ✅ Complete Example

### Full Deploy Workflow with Backup & Rollback
```bash
# ============================================
# STEP 1: Create backup of current version
# ============================================
cd /Users/petersprajc/razvoj3/SE/csirt_demo
./backup_version.sh v1.2_stable

# ============================================
# STEP 2: Deploy new version
# ============================================
# Stop app (Ctrl+C in app terminal)
python3 migrate_add_analyst_tracking.py
python3 app.py

# ============================================
# STEP 3: Test new version
# ============================================
# Open: http://localhost:5002/cim/CIM-2025-04501
# Test:
#   - Login works
#   - Events show badges
#   - Can take events
#   - Badge shows your name

# ============================================
# STEP 4A: If all works - Create backup of new version
# ============================================
# Stop app (Ctrl+C)
./backup_version.sh v1.3_working
python3 app.py

# ============================================
# STEP 4B: If problems - Rollback
# ============================================
# Stop app (Ctrl+C)
./rollback_version.sh list
./rollback_version.sh v1.2_stable_20251009_143022
python3 app.py
```

---

## 🎉 Summary

You now have:
- ✅ **backup_version.sh** - Creates timestamped backups
- ✅ **rollback_version.sh** - Restores previous versions
- ✅ Automatic safety backups
- ✅ Validation and verification
- ✅ Colored, user-friendly output
- ✅ Complete documentation

**Safe to deploy with confidence!** 🚀

---

*Backup & Rollback Scripts Guide*  
*Version: 1.3*  
*Last Updated: October 09, 2025*  
*Status: Production Ready* ✅
