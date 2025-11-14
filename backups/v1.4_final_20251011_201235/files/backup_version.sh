#!/bin/bash
# =============================================================================
# Version Backup Script - v1.3
# Creates timestamped backups of code and database before upgrades
# =============================================================================

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Backup directory
BACKUP_DIR="backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
VERSION_NAME="${1:-v1.3}"  # Default to v1.3 if no version specified
BACKUP_NAME="${VERSION_NAME}_${TIMESTAMP}"

# =============================================================================
# Functions
# =============================================================================

print_header() {
    echo -e "${BLUE}============================================================${NC}"
    echo -e "${BLUE}  CSIRT Demo - Version Backup Script${NC}"
    echo -e "${BLUE}============================================================${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

check_app_running() {
    if pgrep -f "python.*app.py" > /dev/null; then
        print_error "Application is currently running!"
        print_info "Please stop the application first (Ctrl+C in the app terminal)"
        print_info "Or run: pkill -f 'python.*app.py'"
        return 1
    fi
    return 0
}

create_backup_dir() {
    if [ ! -d "$BACKUP_DIR" ]; then
        mkdir -p "$BACKUP_DIR"
        print_success "Created backup directory: $BACKUP_DIR"
    fi
}

backup_database() {
    echo ""
    echo -e "${BLUE}Backing up database...${NC}"
    
    if [ -f "instance/csirt_demo.db" ]; then
        cp instance/csirt_demo.db "$BACKUP_DIR/${BACKUP_NAME}_database.db"
        DB_SIZE=$(du -h "instance/csirt_demo.db" | cut -f1)
        print_success "Database backed up: ${BACKUP_NAME}_database.db ($DB_SIZE)"
    else
        print_error "Database file not found: instance/csirt_demo.db"
        return 1
    fi
}

backup_code_files() {
    echo ""
    echo -e "${BLUE}Backing up code files...${NC}"
    
    local files=(
        "models.py"
        "cim_routes.py"
        "inc_routes.py"
        "inv_routes.py"
        "user_routes.py"
        "app.py"
        "templates/cim_detail.html"
        "templates/inc_detail.html"
        "templates/inv_detail.html"
        "templates/login.html"
    )
    
    local backed_up=0
    
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            # Create directory structure in backup
            backup_file="$BACKUP_DIR/${BACKUP_NAME}_$(echo $file | tr '/' '_')"
            cp "$file" "$backup_file"
            print_success "Backed up: $file"
            ((backed_up++))
        fi
    done
    
    if [ $backed_up -eq 0 ]; then
        print_error "No code files found to backup!"
        return 1
    fi
    
    print_info "Total files backed up: $backed_up"
}

create_manifest() {
    echo ""
    echo -e "${BLUE}Creating backup manifest...${NC}"
    
    MANIFEST_FILE="$BACKUP_DIR/${BACKUP_NAME}_manifest.txt"
    
    cat > "$MANIFEST_FILE" << EOF
CSIRT Demo - Backup Manifest
========================================
Backup Name:     ${BACKUP_NAME}
Version:         ${VERSION_NAME}
Created:         $(date)
Hostname:        $(hostname)
User:            $(whoami)
========================================

Files Included:
EOF
    
    ls -lh "$BACKUP_DIR/${BACKUP_NAME}_"* >> "$MANIFEST_FILE"
    
    echo "" >> "$MANIFEST_FILE"
    echo "To restore this backup, run:" >> "$MANIFEST_FILE"
    echo "./rollback_version.sh ${BACKUP_NAME}" >> "$MANIFEST_FILE"
    
    print_success "Manifest created: ${BACKUP_NAME}_manifest.txt"
}

create_restore_info() {
    echo ""
    echo -e "${BLUE}Creating restore instructions...${NC}"
    
    INFO_FILE="$BACKUP_DIR/${BACKUP_NAME}_RESTORE.txt"
    
    cat > "$INFO_FILE" << EOF
=============================================================================
RESTORE INSTRUCTIONS FOR: ${BACKUP_NAME}
=============================================================================

This backup was created on: $(date)
Version: ${VERSION_NAME}

=============================================================================
QUICK RESTORE
=============================================================================

To restore this backup automatically:

    ./rollback_version.sh ${BACKUP_NAME}

=============================================================================
MANUAL RESTORE (if script fails)
=============================================================================

1. Stop the application:
   pkill -f 'python.*app.py'

2. Restore database:
   cp backups/${BACKUP_NAME}_database.db instance/csirt_demo.db

3. Restore code files:
   cp backups/${BACKUP_NAME}_models.py models.py
   cp backups/${BACKUP_NAME}_cim_routes.py cim_routes.py
   cp backups/${BACKUP_NAME}_inc_routes.py inc_routes.py
   cp backups/${BACKUP_NAME}_inv_routes.py inv_routes.py
   cp backups/${BACKUP_NAME}_user_routes.py user_routes.py
   cp backups/${BACKUP_NAME}_app.py app.py
   cp backups/${BACKUP_NAME}_templates_cim_detail.html templates/cim_detail.html
   cp backups/${BACKUP_NAME}_templates_inc_detail.html templates/inc_detail.html
   cp backups/${BACKUP_NAME}_templates_inv_detail.html templates/inv_detail.html
   cp backups/${BACKUP_NAME}_templates_login.html templates/login.html

4. Restart application:
   python3 app.py

=============================================================================
VERIFY RESTORE
=============================================================================

After restore, verify:
- Application starts without errors
- Can login at http://localhost:5002
- All features work as expected

=============================================================================
EOF
    
    print_success "Restore instructions: ${BACKUP_NAME}_RESTORE.txt"
}

show_summary() {
    echo ""
    echo -e "${GREEN}============================================================${NC}"
    echo -e "${GREEN}  Backup Complete!${NC}"
    echo -e "${GREEN}============================================================${NC}"
    echo ""
    echo -e "${YELLOW}Backup Name:${NC} ${BACKUP_NAME}"
    echo -e "${YELLOW}Location:${NC} $BACKUP_DIR/"
    echo ""
    echo -e "${YELLOW}Files Created:${NC}"
    ls -lh "$BACKUP_DIR/${BACKUP_NAME}_"* | awk '{print "  " $9 " (" $5 ")"}'
    echo ""
    echo -e "${YELLOW}Total Size:${NC} $(du -sh $BACKUP_DIR/${BACKUP_NAME}_* | awk '{sum+=$1} END {print sum}' | numfmt --to=iec)"
    echo ""
    echo -e "${GREEN}To restore this backup, run:${NC}"
    echo -e "  ${BLUE}./rollback_version.sh ${BACKUP_NAME}${NC}"
    echo ""
}

list_existing_backups() {
    echo ""
    echo -e "${BLUE}Existing Backups:${NC}"
    if ls "$BACKUP_DIR/"*_manifest.txt 1> /dev/null 2>&1; then
        echo ""
        for manifest in "$BACKUP_DIR/"*_manifest.txt; do
            backup_name=$(basename "$manifest" "_manifest.txt")
            backup_date=$(head -n 5 "$manifest" | grep "Created:" | cut -d: -f2-)
            echo -e "  ${YELLOW}•${NC} $backup_name ${GREEN}($backup_date)${NC}"
        done
        echo ""
    else
        echo -e "  ${YELLOW}No existing backups found${NC}"
        echo ""
    fi
}

# =============================================================================
# Main Script
# =============================================================================

main() {
    print_header
    
    echo -e "${YELLOW}Backup Version:${NC} ${VERSION_NAME}"
    echo -e "${YELLOW}Backup Name:${NC} ${BACKUP_NAME}"
    echo ""
    
    # Check if app is running (warning only, don't stop)
    if pgrep -f "python.*app.py" > /dev/null; then
        print_info "Warning: Application appears to be running"
        print_info "For best results, stop the app before backing up"
        echo ""
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo ""
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo "Backup cancelled."
            exit 0
        fi
    fi
    
    # Create backup directory
    create_backup_dir || exit 1
    
    # Perform backups
    backup_database || exit 1
    backup_code_files || exit 1
    
    # Create documentation
    create_manifest || exit 1
    create_restore_info || exit 1
    
    # Show summary
    show_summary
    
    # List all backups
    list_existing_backups
    
    print_success "Backup completed successfully!"
    echo ""
}

# Run main function
main "$@"
