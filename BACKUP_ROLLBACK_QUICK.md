# 🎯 Backup & Rollback - QUICK REFERENCE

**Location:** `/Users/petersprajc/razvoj3/SE/csirt_demo/`

---

## ⚡ Quick Commands

### Create Backup
```bash
./backup_version.sh v1.2
```

### List Backups
```bash
./rollback_version.sh list
```

### Rollback
```bash
./rollback_version.sh v1.2_20251009_143022
```

---

## 🚀 Deploy v1.3 with Safety

```bash
# 1. Backup current (v1.2)
./backup_version.sh v1.2

# 2. Stop app
# Press Ctrl+C in app terminal

# 3. Migrate
python3 migrate_add_analyst_tracking.py

# 4. Start
python3 app.py

# 5. Test
http://localhost:5002/cim/CIM-2025-04501

# 6. If problems, rollback:
./rollback_version.sh v1.2_YYYYMMDD_HHMMSS
```

---

## 📋 Workflows

### Before Major Change
```bash
./backup_version.sh v1.2_stable
```

### If Something Breaks
```bash
./rollback_version.sh list
./rollback_version.sh v1.2_20251009_143022
python3 app.py
```

### Weekly Backup
```bash
./backup_version.sh weekly_$(date +%Y%m%d)
```

---

## 🔍 Troubleshooting

### Scripts not executable?
```bash
chmod +x backup_version.sh rollback_version.sh
```

### App still running?
```bash
pkill -f 'python.*app.py'
```

### Check backup integrity?
```bash
ls -lh backups/v1.2_*
```

---

## 📁 What Gets Backed Up

✅ Database (instance/csirt_demo.db)  
✅ Python files (models.py, *_routes.py, app.py)  
✅ Templates (templates/*.html)  
✅ Manifest & restore instructions  

---

## ✅ Full Deployment Checklist

- [ ] Create backup: `./backup_version.sh v1.2`
- [ ] Stop app (Ctrl+C)
- [ ] Run migration: `python3 migrate_add_analyst_tracking.py`
- [ ] Start app: `python3 app.py`
- [ ] Test features
- [ ] If OK: Create v1.3 backup
- [ ] If problems: Rollback using script

---

## 🎯 Examples

```bash
# Create backup with version name
./backup_version.sh v1.2

# Create backup with description
./backup_version.sh v1.2_before_feature_X

# See all backups
./rollback_version.sh list

# Restore specific backup
./rollback_version.sh v1.2_20251009_143022

# After restore, start app
python3 app.py
```

---

## 📖 Full Documentation

See **BACKUP_ROLLBACK_GUIDE.md** for:
- Detailed usage
- All features
- Troubleshooting
- Best practices

---

**Ready to use!** 🚀

---

*Quick Reference Card*  
*Version: 1.3*  
*Scripts: backup_version.sh, rollback_version.sh*
