#!/bin/bash
# State Flow Phase 3 - Quick Test Script
# Run this to verify the implementation works

echo "🧪 State Flow Phase 3 - Test Script"
echo "===================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if app is running
echo "📡 Checking if Flask app is running..."
if curl -s http://localhost:5000/ > /dev/null; then
    echo -e "${GREEN}✅ App is running${NC}"
else
    echo -e "${RED}❌ App is not running!${NC}"
    echo ""
    echo "Start the app first:"
    echo "  cd /Users/petersprajc/razvoj3/SE/csirt_demo"
    echo "  python app.py"
    exit 1
fi

echo ""
echo "📋 Test Cases to Verify Manually:"
echo "================================"
echo ""

echo "1. ${YELLOW}Test Component Files Exist${NC}"
echo "   [ ] templates/components/state_actions.html exists"
echo "   [ ] templates/components/status_badge.html exists"
echo ""

echo "2. ${YELLOW}Test Case Detail Page${NC}"
echo "   [ ] Open: http://localhost:5000/cim/CIM-2025-04523"
echo "   [ ] Status badge displays with icon + label"
echo "   [ ] Action buttons appear below badge"
echo "   [ ] Hint text shows available transitions"
echo ""

echo "3. ${YELLOW}Test State Transitions${NC}"
echo "   [ ] Click 'Reopen Case' (if resolved)"
echo "   [ ] Click 'Set to In Progress'"
echo "   [ ] Click 'Resolve Case'"
echo "   [ ] Confirm dialog appears"
echo "   [ ] Toast notification shows"
echo "   [ ] Page reloads after success"
echo ""

echo "4. ${YELLOW}Test UI Behavior${NC}"
echo "   [ ] Buttons disable during operation"
echo "   [ ] Colors match action types (green/blue/orange)"
echo "   [ ] Icons display correctly (✓, 📂, ✉️, ⚠️)"
echo "   [ ] Hover effects work"
echo ""

echo "5. ${YELLOW}Test Different Case States${NC}"
echo "   [ ] NEW case → shows Reopen button"
echo "   [ ] OPEN case → shows substatus buttons"
echo "   [ ] RESOLVED case → shows Reopen button"
echo "   [ ] Each state shows correct available actions"
echo ""

echo "6. ${YELLOW}Test Error Handling${NC}"
echo "   [ ] Cancel confirmation → no state change"
echo "   [ ] Invalid transition → error message"
echo "   [ ] Network error → error toast"
echo ""

echo "7. ${YELLOW}Test Accessibility${NC}"
echo "   [ ] Tab key navigates through buttons"
echo "   [ ] Enter key activates button"
echo "   [ ] Button labels are clear"
echo ""

echo ""
echo "🔍 Quick File Check:"
echo "==================="

# Check component files
if [ -f "/Users/petersprajc/razvoj3/SE/csirt_demo/templates/components/state_actions.html" ]; then
    echo -e "${GREEN}✅${NC} state_actions.html exists"
else
    echo -e "${RED}❌${NC} state_actions.html missing!"
fi

if [ -f "/Users/petersprajc/razvoj3/SE/csirt_demo/templates/components/status_badge.html" ]; then
    echo -e "${GREEN}✅${NC} status_badge.html exists"
else
    echo -e "${RED}❌${NC} status_badge.html missing!"
fi

echo ""
echo "📊 Quick API Test:"
echo "=================="

# Test available-transitions endpoint
echo ""
echo "Testing: /api/cim/cases/CIM-2025-04523/available-transitions"
RESPONSE=$(curl -s http://localhost:5000/api/cim/cases/CIM-2025-04523/available-transitions)

if echo "$RESPONSE" | grep -q "current"; then
    echo -e "${GREEN}✅${NC} API endpoint works"
    echo "Current state: $(echo "$RESPONSE" | grep -o '"name":"[^"]*"' | head -1 | cut -d'"' -f4)"
else
    echo -e "${RED}❌${NC} API endpoint failed"
    echo "Response: $RESPONSE"
fi

echo ""
echo "🌐 Quick Links:"
echo "==============="
echo "• Case Detail: http://localhost:5000/cim/CIM-2025-04523"
echo "• Case List: http://localhost:5000/cim"
echo ""
echo "✨ Phase 3 implementation complete!"
echo "   Next: Open a case in your browser and test the state actions"
