# Complete Command Line Instructions - CyberGuard AI

## 🪟 Windows PowerShell - Complete Run Commands

### ⚡ Quick Start (Copy & Paste These Commands)

---

## Step 1: Navigate to Project Directory

```powershell
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL"
```

---

## Step 2: Set API Key

```powershell
$env:API_KEY = "test_secret_key_123"
```

---

## Step 3: Start Backend Server

```powershell
cd backend
.\run_server.ps1
```

**OR Manual Setup:**

```powershell
# Create virtual environment (if not exists)
python -m venv .venv

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create logs directory
New-Item -ItemType Directory -Force -Path logs

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Step 4: Test API (Open NEW PowerShell Window)

```powershell
# Navigate to project
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL\backend"

# Set API key
$env:API_KEY = "test_secret_key_123"

# Run test script
.\test_api.ps1
```

**OR Manual Tests:**

```powershell
# Test 1: Health Check
curl http://localhost:8000/

# Test 2: Text Analysis
curl -X POST "http://localhost:8000/api/analyze/text" -H "x-api-key: test_secret_key_123" -H "Content-Type: application/x-www-form-urlencoded" -d "text=You are terrible"

# Test 3: Ad Moderation
$body = @{text="Sponsored offer: Click here now!"; url="https://ads.example.com/promo"} | ConvertTo-Json
curl -X POST "http://localhost:8000/api/moderate/ad" -H "x-api-key: test_secret_key_123" -H "Content-Type: application/json" -Body $body

# Test 4: Metrics
curl http://localhost:8000/metrics

# Test 5: API Documentation (Open in browser)
# http://localhost:8000/docs
```

---

## Step 5: Test Frontend

```powershell
# Open frontend in browser
Start-Process "frontend\index.html"
```

**OR manually:**
1. Navigate to `frontend` folder
2. Open `index.html` in browser
3. Set API Base: `http://localhost:8000`
4. Set API Key: `test_secret_key_123`
5. Click Save
6. Test all modules

---

## 🔄 Complete Single Command Block (Copy All)

```powershell
# Navigate to project
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL"

# Set API key
$env:API_KEY = "test_secret_key_123"

# Go to backend
cd backend

# Create virtual environment (if needed)
if (-Not (Test-Path ".venv")) {
    python -m venv .venv
}

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create logs directory
New-Item -ItemType Directory -Force -Path logs

# Start server
Write-Host "Starting server on http://localhost:8000" -ForegroundColor Green
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Metrics: http://localhost:8000/metrics" -ForegroundColor Green
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🧪 Test Commands (Run in New PowerShell Window)

```powershell
# Set API key
$env:API_KEY = "test_secret_key_123"

# Health Check
Write-Host "Test 1: Health Check" -ForegroundColor Yellow
curl http://localhost:8000/

# Text Analysis
Write-Host "`nTest 2: Text Analysis" -ForegroundColor Yellow
curl -X POST "http://localhost:8000/api/analyze/text" -H "x-api-key: $env:API_KEY" -H "Content-Type: application/x-www-form-urlencoded" -d "text=You are terrible and I hate you"

# Ad Moderation
Write-Host "`nTest 3: Ad Moderation" -ForegroundColor Yellow
$body = '{"text": "Sponsored offer: Click here now!", "url": "https://ads.example.com/promo"}' | ConvertTo-Json -Compress
Invoke-RestMethod -Uri "http://localhost:8000/api/moderate/ad" -Method Post -Headers @{"x-api-key"=$env:API_KEY; "Content-Type"="application/json"} -Body $body

# Metrics
Write-Host "`nTest 4: Metrics" -ForegroundColor Yellow
curl http://localhost:8000/metrics | Select-Object -First 20
```

---

## 📋 Alternative: Using run_server.ps1 Script

```powershell
# Navigate to backend
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL\backend"

# Set API key
$env:API_KEY = "test_secret_key_123"

# Run server script
.\run_server.ps1
```

---

## 🔍 Verify Installation

```powershell
# Check Python version
python --version

# Check if virtual environment exists
Test-Path "backend\.venv"

# Check if dependencies are installed
cd backend
.venv\Scripts\Activate.ps1
pip list | Select-String "fastapi|torch|transformers"

# Check if server is running
curl http://localhost:8000/
```

---

## 🐛 Troubleshooting Commands

```powershell
# Fix PowerShell execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process on port 8000 (if needed)
# Find PID from above command, then:
# taskkill /PID <PID> /F

# Reinstall dependencies
cd backend
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall

# Clear Python cache
Remove-Item -Recurse -Force backend\app\__pycache__
Remove-Item -Recurse -Force backend\app\models\__pycache__
Remove-Item -Recurse -Force backend\app\utils\__pycache__

# Check logs
Get-Content backend\logs\results.csv -Tail 10
```

---

## 🚀 Deployment Test Commands

```powershell
# Test with production-like settings
$env:API_KEY = "production_secret_key_123"
$env:MONGODB_URI = "mongodb://localhost:27017/"
cd backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

---

## 📊 Monitor Commands

```powershell
# Watch logs in real-time
Get-Content backend\logs\results.csv -Wait -Tail 10

# Check server status
curl http://localhost:8000/

# Check metrics
curl http://localhost:8000/metrics | Select-String "cyberguard_requests_total"

# Check process
Get-Process python | Where-Object {$_.Path -like "*backend*"}
```

---

## ✅ Quick Verification Checklist

Run these commands to verify everything works:

```powershell
# 1. Check Python
python --version

# 2. Check virtual environment
Test-Path "backend\.venv"

# 3. Check server is running
curl http://localhost:8000/

# 4. Check API endpoint
curl -X POST "http://localhost:8000/api/analyze/text" -H "x-api-key: test_secret_key_123" -H "Content-Type: application/x-www-form-urlencoded" -d "text=test"

# 5. Check metrics
curl http://localhost:8000/metrics

# 6. Check logs
Test-Path "backend\logs\results.csv"
```

---

## 🎯 Complete Workflow (Copy & Run)

```powershell
# ============================================
# CyberGuard AI - Complete Setup & Run
# ============================================

# 1. Navigate to project
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL"

# 2. Set API key
$env:API_KEY = "test_secret_key_123"

# 3. Setup backend
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
New-Item -ItemType Directory -Force -Path logs

# 4. Start server
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Server Starting..." -ForegroundColor Green
Write-Host "API: http://localhost:8000" -ForegroundColor Green
Write-Host "Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Metrics: http://localhost:8000/metrics" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📝 Notes

- **First Run**: Models download on first API call (5-10 minutes)
- **API Key**: Set `$env:API_KEY` in each PowerShell window
- **Port**: Default is 8000, change if needed
- **Logs**: Saved to `backend\logs\results.csv`
- **Frontend**: Open `frontend\index.html` in browser

---

## 🔗 Useful URLs (After Server Starts)

- **API Root**: http://localhost:8000/
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Metrics**: http://localhost:8000/metrics
- **Frontend**: Open `frontend\index.html` in browser

---

**Ready to run! Copy the commands above and execute in PowerShell.** 🚀

