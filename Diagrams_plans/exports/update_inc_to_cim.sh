#!/bin/bash
# Update all files from INC to CIM prefix
# Run this script from: /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans

echo "🔄 Starting INC → CIM update..."
echo "================================"

# Change to diagrams directory
cd /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans

# Function to update file
update_file() {
    file="$1"
    if [ -f "$file" ]; then
        echo "📝 Updating: $file"
        
        # Create backup
        cp "$file" "${file}.backup"
        
        # Perform replacements
        sed -i '' 's/INC-YYYY-NNNNNN/CIM-YYYY-NNNNNN/g' "$file"
        sed -i '' 's/INC-\\\d{4}-\\\d{6}/CIM-\\\d{4}-\\\d{6}/g' "$file"
        sed -i '' 's/INC-\[0-9\]{4}-\[0-9\]{6}/CIM-\[0-9\]{4}-\[0-9\]{6}/g' "$file"
        sed -i '' 's/INC-2025-[0-9]\{6\}/CIM-2025-\1/g' "$file"
        sed -i '' 's/\[INC-/\[CIM-/g' "$file"
        sed -i '' 's/Regex: INC-/Regex: CIM-/g' "$file"
        sed -i '' 's/ticket_id.*INC-/ticket_id = CIM-/g' "$file"
        sed -i '' 's/Format: INC/Format: CIM/g' "$file"
        
        echo "  ✅ Updated"
    else
        echo "  ⚠️  File not found: $file"
    fi
}

# Update main documentation
echo ""
echo "📚 Updating main documentation..."
update_file "TICKET_SYSTEM_FLOW_DIAGRAM.md"
update_file "QUICK_REFERENCE.md"
update_file "README.md"

# Update exports
echo ""
echo "📊 Updating diagram exports..."
cd exports

update_file "INDEX.md"
update_file "EXPORT_SUMMARY.md"
update_file "README.md"
update_file "index.html"

# Update all .mmd files
echo ""
echo "🎨 Updating Mermaid source files..."
for mmd in *.mmd; do
    if [ -f "$mmd" ]; then
        update_file "$mmd"
    fi
done

# Update individual HTML files
echo ""
echo "🌐 Updating individual HTML files..."
for html in 4.*.html; do
    if [ -f "$html" ]; then
        update_file "$html"
    fi
done

# Regenerate diagrams
echo ""
echo "🔄 Regenerating diagram exports..."
if command -v mmdc &> /dev/null; then
    echo "Found mermaid-cli, regenerating diagrams..."
    ./batch_export.sh
else
    echo "⚠️  mermaid-cli not found. Diagrams not regenerated."
    echo "Install with: npm install -g @mermaid-js/mermaid-cli"
fi

echo ""
echo "================================"
echo "✅ Update complete!"
echo ""
echo "📋 Summary:"
echo "  - Updated all documentation files"
echo "  - Updated all Mermaid diagram sources"
echo "  - Updated HTML files"
if command -v mmdc &> /dev/null; then
    echo "  - Regenerated PNG/SVG exports"
fi
echo ""
echo "💡 Backups created with .backup extension"
echo "   To restore: rm *.backup"
echo ""
echo "🎯 All ticket IDs now use CIM prefix (CIM-YYYY-NNNNNN)"
