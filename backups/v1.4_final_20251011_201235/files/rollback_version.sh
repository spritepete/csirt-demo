#!/bin/bash
# =============================================================================
# Version Rollback Script - v1.3
# Restores previous version from timestamped backups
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
BACKUP_NAME="$1"

# =============================================================================
# Functions
# =============================================================================

print_header() {
    echo -e "${BLUE}============================================================${NC}"
    echo -e "${BLUE}  CSIRT Demo - Version Rollback Script${NC}"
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

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

list_available_backups() {
    echo -e "${BLUE}Available Backups:${NC}"
    echo ""
    
    if [ ! -d "$BACKUP_DIR" ] || [ -z "$(ls -A $BACKUP_DIR/*_manifest.txt 2>/dev/null)" ]; then
        print_error "No backups found in $BACKUP_DIR/"
        echo ""
        print_info "Create a backup first using: ./backup_version.sh"
        return 1
    fi
    
    local count=0
    for manifest in "$BACKUP_DIR/"*_manifest.txt; do
        if [ -f "$manifest" ]; then
            ((count++))
            backup_name=$(basename "$manifest" "_manifest.txt")
            
            # Extract info from manifest
            created=$(grep "Created:" "$manifest" | cut -d: -f2- | xargs)
            version=$(grep "Version:" "$manifest" | cut -d: -f2 | xargs)
            
            # Get backup size
            backup_size=$(du -sh "$BACKUP_DIR/${backup_name}_"* 2>/dev/null | awk '{print $1}' | head -1)
            
            echo -e "${YELLOW}[$count]${NC} ${GREEN}$backup_name${NC}"
            echo "    Version: $version"
            echo "    Created: $created"
            echo "    Size: $backup_size"
            echo ""
        fi
    done
    
    if [ $count -eq 0 ]; then
        print_error "No valid backups found"
        return 1
    fi
    
    return 0
}

validate_backup() {
    local backup=$1
    
    echo -e "${BLUE}Validating backup: ${backup}${NC}"
    echo ""
    
    # Check if backup exists
    if [ ! -f "$BACKUP_DIR/${backup}_manifest.txt" ]; then
        print_error "Backup not found: $backup"
        echo ""
        print_info "Available backups:"
        list_available_backups
        return 1
    fi
    
    # Check required files
    local required_files=(
        "${backup}_database.db"
        "${backup}_models.py"
        "${backup}_cim_routes.py"
        "${backup}_app.py"
    )
    
    local missing=0
    for file in "${required_files[@]}"; do
        if [ ! -f "$BACKUP_DIR/$file" ]; then
            print_error "Missing backup file: $file"
            ((missing++))
        else
            print_success "Found: $file"
        fi
    done
    
    if [ $missing -gt 0 ]; then
        print_error "Backup is incomplete! Missing $missing files."
        return 1
    fi
    
    echo ""
    print_success "Backup validation passed"
    return 0
}

stop_application() {
    echo ""
    echo -e "${BLUE}Stopping application...${NC}"
    
    if pgrep -f "python.*app.py" > /dev/null; then
        pkill -f "python.*app.py"
        sleep 2
        
        if pgrep -f "python.*app.py" > /dev/null; then
            print_warning "Application still running, force killing..."
            pkill -9 -f "python.*app.py"
            sleep 1
        fi
        
        print_success "Application stopped"
    else
        print_info "Application not running"
    fi
}

create_current_backup() {
    echo ""
    echo -e "${BLUE}Creating safety backup of current state...${NC}"
    
    local safety_backup="emergency_backup_$(date +%Y%m%d_%H%M%S)"
    
    # Backup current database
    if [ -f "instance/csirt_demo.db" ]; then
        cp instance/csirt_demo.db "$BACKUP_DIR/${safety_backup}_database.db"
        print_success "Current database backed up"
    fi
    
    # Backup current models.py
    if [ -f "models.py" ]; then
        cp models.py "$BACKUP_DIR/${safety_backup}_models.py"
        print_success "Current models.py backed up"
    fi
    
    print_info "Safety backup created: ${safety_backup}"
    echo -e "${YELLOW}If rollback fails, you can restore using: ./rollback_version.sh ${safety_backup}${NC}"
}

restore_database() {
    local backup=$1
    
    echo ""
    echo -e "${BLUE}Restoring database...${NC}"
    
    local db_file="$BACKUP_DIR/${backup}_database.db"
    
    if [ ! -f "$db_file" ]; then
        print_error "Database backup not found: $db_file"
        return 1
    fi
    
    # Backup current (already done in create_current_backup, but double-check)
    if [ -f "instance/csirt_demo.db" ]; then
        cp instance/csirt_demo.db "instance/csirt_demo.db.before_rollback"
    fi
    
    # Restore
    cp "$db_file" "instance/csirt_demo.db"
    
    if [ $? -eq 0 ]; then
        db_size=$(du -h "instance/csirt_demo.db" | cut -f1)
        print_success "Database restored ($db_size)"
        return 0
    else
        print_error "Failed to restore database"
        return 1
    fi
}

restore_code_files() {
    local backup=$1
    
    echo ""
    echo -e "${BLUE}Restoring code files...${NC}"
    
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
    
    local restored=0
    local failed=0
    
    for file in "${files[@]}"; do
        backup_file="$BACKUP_DIR/${backup}_$(echo $file | tr '/' '_')"
        
        if [ -f "$backup_file" ]; then
            # Create directory if needed (for templates)
            mkdir -p "$(dirname "$file")"
            
            # Restore file
            cp "$backup_file" "$file"
            
            if [ $? -eq 0 ]; then
                print_success "Restored: $file"
                ((restored++))
            else
                print_error "Failed to restore: $file"
                ((failed++))
            fi
        fi
    done
    
    echo ""
    print_info "Files restored: $restored"
    
    if [ $failed -gt 0 ]; then
        print_warning "Files failed: $failed"
        return 1
    fi
    
    return 0
}

verify_restore() {
    echo ""
    echo -e "${BLUE}Verifying restore...${NC}"
    
    # Check Python syntax
    if command -v python3 &> /dev/null; then
        python3 -m py_compile models.py 2>/dev/null
        if [ $? -eq 0 ]; then
            print_success "models.py syntax OK"
        else
            print_error "models.py has syntax errors"
            return 1
        fi
        
        python3 -m py_compile app.py 2>/dev/null
        if [ $? -eq 0 ]; then
            print_success "app.py syntax OK"
        else
            print_error "app.py has syntax errors"
            return 1
        fi
    fi
    
    # Check database exists
    if [ -f "instance/csirt_demo.db" ]; then
        db_size=$(du -h "instance/csirt_demo.db" | cut -f1)
        print_success "Database exists ($db_size)"
    else
        print_error "Database missing after restore"
        return 1
    fi
    
    # Check key files exist
    local key_files=("models.py" "app.py" "cim_routes.py")
    for file in "${key_files[@]}"; do
        if [ -f "$file" ]; then
            print_success "$file exists"
        else
            print_error "$file missing after restore"
            return 1
        fi
    done
    
    echo ""
    print_success "Verification passed"
    return 0
}

show_start_instructions() {
    echo ""
    echo -e "${GREEN}============================================================${NC}"
    echo -e "${GREEN}  Rollback Complete!${NC}"
    echo -e "${GREEN}============================================================${NC}"
    echo ""
    echo -e "${YELLOW}Next Steps:${NC}"
    echo ""
    echo -e "1. Start the application:"
    echo -e "   ${BLUE}python3 app.py${NC}"
    echo ""
    echo -e "2. Test in browser:"
    echo -e "   ${BLUE}http://localhost:5002${NC}"
    echo ""
    echo -e "3. Verify functionality:"
    echo -e "   - Can you login?"
    echo -e "   - Do CIM cases load?"
    echo -e "   - Are features working?"
    echo ""
    echo -e "${YELLOW}If issues persist:${NC}"
    echo -e "   Check emergency backup: emergency_backup_*"
    echo ""
}

show_usage() {
    echo "Usage: $0 <backup_name>"
    echo ""
    echo "Example:"
    echo "  $0 v1.2_20251009_143022"
    echo ""
    echo "To see available backups:"
    echo "  $0 list"
    echo ""
}

# =============================================================================
# Main Script
# =============================================================================

main() {
    print_header
    
    # Check if backup directory exists
    if [ ! -d "$BACKUP_DIR" ]; then
        print_error "Backup directory not found: $BACKUP_DIR"
        echo ""
        print_info "Create a backup first using: ./backup_version.sh"
        exit 1
    fi
    
    # Handle list command
    if [ "$1" == "list" ] || [ -z "$1" ]; then
        list_available_backups
        if [ $? -eq 0 ]; then
            echo ""
            echo -e "${YELLOW}To restore a backup, run:${NC}"
            echo -e "  ${BLUE}./rollback_version.sh <backup_name>${NC}"
            echo ""
        fi
        exit 0
    fi
    
    # Validate backup exists and is complete
    validate_backup "$BACKUP_NAME" || exit 1
    
    # Show backup info
    echo ""
    echo -e "${YELLOW}Restoring backup:${NC} ${GREEN}${BACKUP_NAME}${NC}"
    echo ""
    
    # Confirm
    print_warning "This will restore the application to a previous version"
    print_warning "Current state will be backed up first"
    echo ""
    read -p "Continue with rollback? (y/N): " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Rollback cancelled."
        exit 0
    fi
    
    echo ""
    echo -e "${BLUE}Starting rollback process...${NC}"
    
    # Stop application
    stop_application || exit 1
    
    # Create safety backup
    create_current_backup
    
    # Restore database
    restore_database "$BACKUP_NAME" || {
        print_error "Database restore failed!"
        exit 1
    }
    
    # Restore code files
    restore_code_files "$BACKUP_NAME" || {
        print_error "Code restore failed!"
        exit 1
    }
    
    # Verify restore
    verify_restore || {
        print_error "Restore verification failed!"
        echo ""
        print_warning "Application may not work correctly"
        echo ""
        read -p "Try to start anyway? (y/N): " -n 1 -r
        echo ""
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    }
    
    # Show instructions
    show_start_instructions
    
    print_success "Rollback completed successfully!"
    echo ""
}

# Run main function
main "$@"
