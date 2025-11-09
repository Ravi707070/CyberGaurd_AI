#!/bin/bash
# CyberGuard AI - API Test Script (Linux/Mac)

echo "========================================"
echo "CyberGuard AI - API Test Suite"
echo "========================================"
echo ""

# Configuration
API_BASE="http://localhost:8000"
API_KEY="${API_KEY:-}"

if [ -z "$API_KEY" ]; then
    echo "WARNING: API_KEY not set. Tests will run without authentication."
    echo "Set API_KEY with: export API_KEY='your_secret_key'"
    echo ""
fi

# Test 1: Health Check
echo "Test 1: Health Check..."
if curl -s -f "$API_BASE/" > /dev/null; then
    RESPONSE=$(curl -s "$API_BASE/")
    echo "✓ Health check passed: $RESPONSE"
else
    echo "✗ Health check failed"
    exit 1
fi

# Test 2: Metrics Endpoint
echo "Test 2: Metrics Endpoint..."
if curl -s -f "$API_BASE/metrics" > /dev/null; then
    echo "✓ Metrics endpoint accessible"
else
    echo "✗ Metrics endpoint failed"
fi

# Test 3: Text Analysis
echo "Test 3: Text Analysis..."
RESPONSE=$(curl -s -X POST "$API_BASE/api/analyze/text" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "text=You are terrible and I hate you")
if [ $? -eq 0 ]; then
    echo "✓ Text analysis passed: $RESPONSE"
else
    echo "✗ Text analysis failed"
fi

# Test 4: Ad Moderation (Text)
echo "Test 4: Ad Moderation (Text)..."
RESPONSE=$(curl -s -X POST "$API_BASE/api/moderate/ad" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"text": "Sponsored offer: Click here now!", "url": "https://ads.example.com/promo"}')
if [ $? -eq 0 ]; then
    echo "✓ Ad moderation passed: $RESPONSE"
else
    echo "✗ Ad moderation failed"
fi

echo ""
echo "========================================"
echo "Test Suite Complete"
echo "========================================"
echo ""
echo "Note: Image and Video tests require actual files."
echo "You can test them manually using the frontend or curl."

