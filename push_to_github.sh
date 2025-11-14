#!/bin/bash

# ============================================
# CSIRT Demo v2.0 - GitHub Push Script
# ============================================
# This script commits and pushes the project to GitHub
# Run this manually after reviewing changes
# ============================================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project info
PROJECT_DIR="/Users/petersprajc/razvoj3/SE/csirt_demo"
VERSION="2.0"
COMMIT_MSG="Release v2.0 - Complete CSIRT Demo System

- Three-application architecture (CIM, INC, INV)
- Advanced state management with 18 states
- Email simulation and auto-assignment
- Cross-application integration
- Comprehensive documentation (50+ files)
- Production-ready with test data"

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}CSIRT Demo v2.0 - GitHub Push${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

# Navigate to project directory
cd "$PROJECT_DIR"
echo -e "${GREEN}📁 Working directory: $(pwd)${NC}"
echo ""

# ============================================
# Step 1: Initialize Git (if needed)
# ============================================
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}🔧 Initializing Git repository...${NC}"
    git init
    echo -e "${GREEN}✅ Git initialized${NC}"
    echo ""
else
    echo -e "${GREEN}✅ Git repository exists${NC}"
    echo ""
fi

# ============================================
# Step 2: Check for .gitignore
# ============================================
if [ ! -f ".gitignore" ]; then
    echo -e "${YELLOW}📝 Creating .gitignore...${NC}"
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Flask
instance/
.webassets-cache

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Database
*.db-journal

# Logs
*.log

# Environment
.env
.env.local

# Archives (don't commit release packages)
*.tar.gz
*.zip

# Temporary files
*.tmp
*.bak
tmp/
temp/
EOF
    echo -e "${GREEN}✅ .gitignore created${NC}"
    echo ""
fi

# ============================================
# Step 3: Show current status
# ============================================
echo -e "${BLUE}📊 Current Git Status:${NC}"
git status --short
echo ""

# ============================================
# Step 4: Add all files
# ============================================
echo -e "${YELLOW}➕ Adding all files to git...${NC}"
git add .
echo -e "${GREEN}✅ Files staged${NC}"
echo ""

# ============================================
# Step 5: Show what will be committed
# ============================================
echo -e "${BLUE}📋 Files to be committed:${NC}"
git status --short
echo ""

# ============================================
# Step 6: Commit
# ============================================
echo -e "${YELLOW}💾 Committing changes...${NC}"
git commit -m "$COMMIT_MSG" || {
    echo -e "${YELLOW}⚠️  Nothing to commit or commit failed${NC}"
    echo -e "${YELLOW}   This might be because:${NC}"
    echo -e "${YELLOW}   - No changes were made${NC}"
    echo -e "${YELLOW}   - Files are already committed${NC}"
}
echo ""

# ============================================
# Step 7: Check for remote
# ============================================
if git remote | grep -q "origin"; then
    echo -e "${GREEN}✅ Remote 'origin' exists${NC}"
    echo -e "${BLUE}   Current remote:${NC}"
    git remote -v
    echo ""
    
    # Ask if user wants to change remote
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}The remote is already configured.${NC}"
    echo -e "${YELLOW}If you want to change it, run:${NC}"
    echo -e "${BLUE}   git remote set-url origin <new-url>${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
else
    echo -e "${RED}❌ No remote repository configured${NC}"
    echo ""
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}⚠️  You need to configure a GitHub remote!${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${BLUE}To add a GitHub remote, run one of:${NC}"
    echo ""
    echo -e "${GREEN}For HTTPS:${NC}"
    echo -e "${BLUE}   git remote add origin https://github.com/YOUR_USERNAME/csirt-demo.git${NC}"
    echo ""
    echo -e "${GREEN}For SSH:${NC}"
    echo -e "${BLUE}   git remote add origin git@github.com:YOUR_USERNAME/csirt-demo.git${NC}"
    echo ""
    echo -e "${YELLOW}Then run this script again to push.${NC}"
    echo ""
    exit 1
fi

# ============================================
# Step 8: Get current branch
# ============================================
BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "main")
echo -e "${BLUE}📌 Current branch: ${BRANCH}${NC}"
echo ""

# ============================================
# Step 9: Push to GitHub
# ============================================
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}🚀 Ready to push to GitHub!${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
read -p "Push to GitHub now? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}⬆️  Pushing to origin/${BRANCH}...${NC}"
    
    # Try to push, set upstream if it's the first push
    if git push -u origin "$BRANCH" 2>&1; then
        echo ""
        echo -e "${GREEN}============================================${NC}"
        echo -e "${GREEN}✅ Successfully pushed to GitHub!${NC}"
        echo -e "${GREEN}============================================${NC}"
        echo ""
        echo -e "${BLUE}📊 Push Summary:${NC}"
        echo -e "   Branch: ${BRANCH}"
        echo -e "   Version: ${VERSION}"
        echo -e "   Remote: $(git remote get-url origin)"
        echo ""
    else
        echo ""
        echo -e "${RED}❌ Push failed!${NC}"
        echo -e "${YELLOW}   Common issues:${NC}"
        echo -e "${YELLOW}   1. Authentication failed - check your credentials${NC}"
        echo -e "${YELLOW}   2. Remote repository doesn't exist - create it on GitHub first${NC}"
        echo -e "${YELLOW}   3. No permission - check repository access${NC}"
        echo ""
        exit 1
    fi
else
    echo ""
    echo -e "${YELLOW}⏸️  Push cancelled${NC}"
    echo -e "${YELLOW}   When ready, run:${NC}"
    echo -e "${BLUE}   ./push_to_github.sh${NC}"
    echo ""
fi

# ============================================
# Step 10: Create GitHub Release Instructions
# ============================================
echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}📦 Next Steps: Create GitHub Release${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""
echo -e "${YELLOW}To create a release on GitHub:${NC}"
echo ""
echo -e "${GREEN}1. Go to your GitHub repository${NC}"
echo -e "${GREEN}2. Click 'Releases' → 'Draft a new release'${NC}"
echo -e "${GREEN}3. Tag: v2.0${NC}"
echo -e "${GREEN}4. Title: CSIRT Demo v2.0${NC}"
echo -e "${GREEN}5. Description:${NC}"
echo ""
echo -e "${BLUE}   Complete CSIRT Incident Management System${NC}"
echo -e "${BLUE}   ${NC}"
echo -e "${BLUE}   Features:${NC}"
echo -e "${BLUE}   - Three-application architecture (CIM, INC, INV)${NC}"
echo -e "${BLUE}   - Advanced 18-state workflow${NC}"
echo -e "${BLUE}   - Email simulation & auto-assignment${NC}"
echo -e "${BLUE}   - Cross-application integration${NC}"
echo -e "${BLUE}   - 50+ documentation files${NC}"
echo ""
echo -e "${GREEN}6. Attach: releases/csirt_demo_v2.0_*.tar.gz${NC}"
echo -e "${GREEN}7. Publish release${NC}"
echo ""

echo -e "${GREEN}✅ Script complete!${NC}"
echo ""
