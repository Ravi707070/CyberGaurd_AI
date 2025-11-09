# CyberGuard AI - API Test Script (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CyberGuard AI - API Test Suite" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$API_BASE = "http://localhost:8000"
$API_KEY = $env:API_KEY

if (-Not $API_KEY) {
    Write-Host "WARNING: API_KEY not set. Tests will run without authentication." -ForegroundColor Yellow
    Write-Host "Set API_KEY with: `$env:API_KEY='your_secret_key'" -ForegroundColor Yellow
    Write-Host ""
    $API_KEY = ""
}

$headers = @{
    "x-api-key" = $API_KEY
}

# Test 1: Health Check
Write-Host "Test 1: Health Check..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$API_BASE/" -Method Get
    Write-Host "✓ Health check passed: $($response.status)" -ForegroundColor Green
} catch {
    Write-Host "✗ Health check failed: $_" -ForegroundColor Red
    exit 1
}

# Test 2: Metrics Endpoint
Write-Host "Test 2: Metrics Endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$API_BASE/metrics" -Method Get
    if ($response.StatusCode -eq 200) {
        Write-Host "✓ Metrics endpoint accessible" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ Metrics endpoint failed: $_" -ForegroundColor Red
}

# Test 3: Text Analysis
Write-Host "Test 3: Text Analysis..." -ForegroundColor Yellow
try {
    $body = @{
        text = "You are terrible and I hate you"
    }
    $response = Invoke-RestMethod -Uri "$API_BASE/api/analyze/text" -Method Post -Headers $headers -Body $body -ContentType "application/x-www-form-urlencoded"
    Write-Host "✓ Text analysis passed:" -ForegroundColor Green
    Write-Host "  Label: $($response.label), Confidence: $($response.confidence)" -ForegroundColor White
} catch {
    Write-Host "✗ Text analysis failed: $_" -ForegroundColor Red
    Write-Host "  Error details: $($_.Exception.Response)" -ForegroundColor Red
}

# Test 4: Ad Moderation (Text)
Write-Host "Test 4: Ad Moderation (Text)..." -ForegroundColor Yellow
try {
    $body = @{
        text = "Sponsored offer: Click here now!"
        url = "https://ads.example.com/promo"
    } | ConvertTo-Json
    $headers["Content-Type"] = "application/json"
    $response = Invoke-RestMethod -Uri "$API_BASE/api/moderate/ad" -Method Post -Headers $headers -Body $body
    Write-Host "✓ Ad moderation passed:" -ForegroundColor Green
    Write-Host "  Action: $($response.action), Reason: $($response.reason)" -ForegroundColor White
    Write-Host "  Label: $($response.label), Confidence: $($response.confidence)" -ForegroundColor White
} catch {
    Write-Host "✗ Ad moderation failed: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Suite Complete" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Note: Image and Video tests require actual files." -ForegroundColor Yellow
Write-Host "You can test them manually using the frontend or curl." -ForegroundColor Yellow

