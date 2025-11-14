#!/bin/bash
# Batch export all diagrams from CSIRT Ticketing System documentation

cd /Users/petersprajc/razvoj3/SE/csirt_demo/Diagrams_plans/exports

echo "Starting batch diagram export..."
echo "================================"

# Array of diagram files to export (already created)
diagrams=(
    "1_main_state_machine"
    "2_email_processing_flow"
    "3.1_take_action"
    "3.2_steal_action"
    "3.3_reject_action"
    "3.4_close_action"
    "5.1_color_determination"
    "5.2_timer_update_logic"
    "6.1_dashboard_queries"
    "6.2_search_implementation"
    "7.1_db_transaction"
    "7.2_email_transaction"
)

# Export each diagram to PNG and SVG
for diagram in "${diagrams[@]}"; do
    if [ -f "${diagram}.mmd" ]; then
        echo "Exporting ${diagram}..."
        
        # Export to PNG
        mmdc -i "${diagram}.mmd" -o "${diagram}.png" -b transparent
        
        # Export to SVG
        mmdc -i "${diagram}.mmd" -o "${diagram}.svg"
        
        echo "  ✓ ${diagram}.png"
        echo "  ✓ ${diagram}.svg"
    else
        echo "  ✗ ${diagram}.mmd not found"
    fi
done

echo "================================"
echo "Batch export complete!"
echo ""
echo "Generated files:"
ls -1 *.png *.svg | wc -l
