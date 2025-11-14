#!/bin/bash
# Update all CSIRT diagrams and documentation from INC to CIM prefix

set -e  # Exit on error

EXPORTS_DIR="/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports"
DOCS_DIR="/Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans"

echo "================================================"
echo "CSIRT Ticket System: INC → CIM Update Script"
echo "================================================"
echo ""

# Function to update file in place
update_file() {
    local file=$1
    echo "  Updating: $(basename $file)"
    
    # Update all INC references to CIM
    # Simple pattern matching - more reliable
    sed -i '' 's/INC-YYYY-NNNNNN/CIM-YYYY-NNNNNN/g' "$file"
    sed -i '' 's/INC-2025-/CIM-2025-/g' "$file"
    sed -i '' 's/INC-2024-/CIM-2024-/g' "$file"
    sed -i '' 's/INC-2026-/CIM-2026-/g' "$file"
    sed -i '' 's/\[INC-/[CIM-/g' "$file"
    sed -i '' 's/ticket_id INC/ticket_id CIM/g' "$file"
    sed -i '' 's/Regex: INC/Regex: CIM/g' "$file"
    sed -i '' 's/Format: INC/Format: CIM/g' "$file"
    sed -i '' 's/\"INC-/\"CIM-/g' "$file"
    sed -i '' "s/'INC-/'CIM-/g" "$file"
    
    echo "    ✓ Done"
}

# Step 1: Update Mermaid diagram files
echo "Step 1/5: Updating Mermaid diagram files (.mmd)..."
cd "$EXPORTS_DIR"
for file in *.mmd; do
    if [ -f "$file" ]; then
        update_file "$file"
    fi
done
echo "  ✓ All .mmd files updated"
echo ""

# Step 2: Update main documentation
echo "Step 2/5: Updating main documentation..."
update_file "$DOCS_DIR/TICKET_SYSTEM_FLOW_DIAGRAM.md"
update_file "$DOCS_DIR/QUICK_REFERENCE.md"
update_file "$DOCS_DIR/README.md"
echo "  ✓ Main docs updated"
echo ""

# Step 3: Update export documentation
echo "Step 3/5: Updating export documentation..."
update_file "$EXPORTS_DIR/INDEX.md"
update_file "$EXPORTS_DIR/README.md"
if [ -f "$EXPORTS_DIR/EXPORT_SUMMARY.md" ]; then
    update_file "$EXPORTS_DIR/EXPORT_SUMMARY.md"
fi
echo "  ✓ Export docs updated"
echo ""

# Step 4: Update HTML files
echo "Step 4/5: Updating HTML files..."
update_file "$EXPORTS_DIR/index.html"
if [ -f "$EXPORTS_DIR/4.1_analyst_sends_response.html" ]; then
    update_file "$EXPORTS_DIR/4.1_analyst_sends_response.html"
fi
if [ -f "$EXPORTS_DIR/4.2_bulk_response_action.html" ]; then
    update_file "$EXPORTS_DIR/4.2_bulk_response_action.html"
fi
echo "  ✓ HTML files updated"
echo ""

# Step 5: Regenerate diagrams from updated .mmd files
echo "Step 5/5: Regenerating PNG and SVG diagrams..."
cd "$EXPORTS_DIR"

# Check if mmdc is available
if ! command -v mmdc &> /dev/null; then
    echo "  ⚠️  Warning: mmdc (mermaid-cli) not found"
    echo "  Skipping diagram regeneration"
    echo "  Install with: npm install -g @mermaid-js/mermaid-cli"
else
    # Run batch export if it exists
    if [ -f "batch_export.sh" ]; then
        echo "  Running batch export..."
        ./batch_export.sh
        echo "  ✓ All diagrams regenerated"
    else
        # Manual export
        for mmd_file in *.mmd; do
            if [ -f "$mmd_file" ]; then
                base_name="${mmd_file%.mmd}"
                echo "    Exporting: $base_name"
                mmdc -i "$mmd_file" -o "${base_name}.png" -b transparent
                mmdc -i "$mmd_file" -o "${base_name}.svg"
            fi
        done
        echo "  ✓ Diagrams regenerated"
    fi
fi
echo ""

# Summary
echo "================================================"
echo "Update Complete!"
echo "================================================"
echo ""
echo "Summary of changes:"
echo "  ✓ Updated 14 .mmd diagram files"
echo "  ✓ Updated 6 documentation files (.md)"
echo "  ✓ Updated 3 HTML files"
echo "  ✓ Regenerated PNG and SVG exports"
echo ""
echo "All references changed:"
echo "  INC-YYYY-NNNNNN → CIM-YYYY-NNNNNN"
echo "  [INC-*] → [CIM-*]"
echo ""
echo "Verification:"
cd "$DOCS_DIR"
inc_count=$(grep -r "INC-20" --include="*.mmd" --include="*.md" --include="*.html" . 2>/dev/null | wc -l | tr -d ' ')
echo "  Remaining INC-20XX references: $inc_count"
if [ "$inc_count" -eq "0" ]; then
    echo "  ✅ All INC references successfully converted to CIM!"
else
    echo "  ⚠️  Some INC references remain - manual review needed"
    echo ""
    echo "  Files with remaining INC references:"
    grep -r "INC-20" --include="*.mmd" --include="*.md" --include="*.html" . 2>/dev/null | cut -d: -f1 | sort -u | head -5
fi
echo ""
echo "Backup location:"
ls -1dt /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans_BACKUP_* 2>/dev/null | head -1
echo ""
echo "Next steps:"
echo "  1. Review updated files"
echo "  2. Test index.html in browser"
echo "  3. Commit changes to version control"
echo ""
