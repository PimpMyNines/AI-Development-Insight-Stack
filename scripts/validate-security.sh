#!/bin/bash
# Security validation script for AI Development Insight Stack
# Run before deploying to production

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=========================================="
echo "Security Validation Check"
echo "=========================================="
echo ""

ERRORS=0
WARNINGS=0

# Check 1: Grafana password
echo -n "Checking Grafana admin password... "
if [ -z "$GRAFANA_ADMIN_PASSWORD" ]; then
    echo -e "${RED}FAIL${NC}"
    echo "  ERROR: GRAFANA_ADMIN_PASSWORD not set in environment"
    ERRORS=$((ERRORS + 1))
elif [ "$GRAFANA_ADMIN_PASSWORD" == "admin" ]; then
    echo -e "${RED}FAIL${NC}"
    echo "  ERROR: Grafana password is still default 'admin'"
    ERRORS=$((ERRORS + 1))
elif [ ${#GRAFANA_ADMIN_PASSWORD} -lt 12 ]; then
    echo -e "${RED}FAIL${NC}"
    echo "  ERROR: Grafana password too short (minimum 12 characters)"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}PASS${NC}"
fi

# Check 2: .env file exists
echo -n "Checking .env file... "
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}WARN${NC}"
    echo "  WARNING: .env file not found - using defaults"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}PASS${NC}"
fi

# Check 3: No .env in git
echo -n "Checking .env not committed to git... "
if git ls-files --error-unmatch .env > /dev/null 2>&1; then
    echo -e "${RED}FAIL${NC}"
    echo "  ERROR: .env file is tracked by git - remove it immediately!"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}PASS${NC}"
fi

# Check 4: TLS configuration (if production)
if [ "$ENVIRONMENT" == "production" ]; then
    echo -n "Checking TLS configuration... "
    if grep -q "insecure: true" configs/otel/collector-config.yaml; then
        echo -e "${RED}FAIL${NC}"
        echo "  ERROR: TLS disabled in production (insecure: true)"
        ERRORS=$((ERRORS + 1))
    else
        echo -e "${GREEN}PASS${NC}"
    fi
fi

# Check 5: Debug logging
echo -n "Checking debug logging... "
if grep -q "verbosity: detailed" configs/otel/collector-config.yaml && [ "$ENVIRONMENT" == "production" ]; then
    echo -e "${YELLOW}WARN${NC}"
    echo "  WARNING: Detailed logging enabled in production"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}PASS${NC}"
fi

# Check 6: User ID hashing enabled
echo -n "Checking user ID hashing... "
if grep -q "action: hash" configs/otel/collector-config.yaml; then
    echo -e "${GREEN}PASS${NC}"
else
    echo -e "${RED}FAIL${NC}"
    echo "  ERROR: User ID hashing not configured"
    ERRORS=$((ERRORS + 1))
fi

# Check 7: Loki authentication (if production)
if [ "$ENVIRONMENT" == "production" ]; then
    echo -n "Checking Loki authentication... "
    if grep -q "auth_enabled: false" configs/loki/local-config.yaml; then
        echo -e "${YELLOW}WARN${NC}"
        echo "  WARNING: Loki authentication disabled in production"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "${GREEN}PASS${NC}"
    fi
fi

# Summary
echo ""
echo "=========================================="
echo "Validation Summary"
echo "=========================================="
if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo "System is ready for deployment."
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠ $WARNINGS warning(s) found${NC}"
    echo "Review warnings before deployment."
    exit 0
else
    echo -e "${RED}✗ $ERRORS error(s) and $WARNINGS warning(s) found${NC}"
    echo "Fix errors before deploying to production."
    exit 1
fi
