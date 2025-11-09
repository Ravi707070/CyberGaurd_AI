# Run Locally - Step by Step Guide

## ✅ Pre-Flight Check

All files are verified and ready to run. Here's how to test everything locally:

---

## 🪟 Windows PowerShell (Recommended)

### Step 1: Open PowerShell in Project Directory
```powershell
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL"
```

### Step 2: Set API Key
```powershell
$env:API_KEY = "test_secret_key_123"
```

### Step 3: Run Backend Server
```powershell
cd backend
.\run_server.ps1
```

**What happens:**
1. ✅ Creates virtual environment (if needed)
2. ✅ Installs all dependencies (torch, transformers, fastapi, etc.)
3. ✅ Downloads models on first request (may take 5-10 minutes)
4. ✅ Starts server on http://localhost:8000

**Expected Output:**
```
========================================
CyberGuard AI - Backend Server
========================================
✓ Python found: Python 3.x.x
✓ Virtual environment activated
✓ Dependencies installed
✓ API_KEY is set
========================================
Starting FastAPI server...
Server will be available at: http://localhost:8000
API Documentation: http://localhost:8000/docs
Metrics: http://localhost:8000/metrics
========================================

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 4: Test API (Open New PowerShell Window)

```powershell
cd "C:\OPEN CHEYADU RA YEDAVA\FINAL_YEAR_PROJECT\PROJECT__FINAL\backend"
$env:API_KEY = "test_secret_key_123"
.\test_api.ps1
```

**Expected Output:**
```
========================================
CyberGuard AI - API Test Suite
========================================
Test 1: Health Check...
✓ Health check passed: {"status":"ok","service":"CyberGuard AI"}
Test 2: Metrics Endpoint...
✓ Metrics endpoint accessible
Test 3: Text Analysis...
✓ Text analysis passed: {"label":"toxic","confidence":0.96}
Test 4: Ad Moderation (Text)...
✓ Ad moderation passed: {"action":"block","reason":"..."}
========================================
Test Suite Complete
========================================
```

---

## 🧪 Manual Testing

### Test 1: Health Check
```powershell
curl http://localhost:8000/
```
**Expected:** `{"status":"ok","service":"CyberGuard AI"}`

### Test 2: Text Analysis
```powershell
curl -X POST "http://localhost:8000/api/analyze/text" `
  -H "x-api-key: test_secret_key_123" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "text=You are terrible"
```
**Expected:** `{"label":"toxic","confidence":0.96}`

### Test 3: Metrics
```powershell
curl http://localhost:8000/metrics
```
**Expected:** Prometheus metrics in text format

### Test 4: API Documentation
Open in browser: http://localhost:8000/docs

---

## 🌐 Frontend Testing

### Step 1: Open Frontend
1. Navigate to `frontend` folder
2. Open `index.html` in browser
3. Configure:
   - **API Base**: `http://localhost:8000`
   - **API Key**: `test_secret_key_123`
4. Click **Save**

### Step 2: Test Each Module
- **Text Module**: Enter toxic text → Click Analyze
- **Image Module**: Upload an image → Click Analyze
- **Video Module**: Upload a video → Click Analyze
- **Ad Module**: Enter ad text → Click Analyze

---

## 📊 Verify Everything Works

### ✅ Checklist:

- [ ] Backend server starts without errors
- [ ] Health check returns `{"status":"ok"}`
- [ ] Metrics endpoint accessible
- [ ] Text analysis returns label and confidence
- [ ] Ad moderation returns action and reason
- [ ] Frontend can connect to backend
- [ ] All 4 modules work in frontend
- [ ] Logs are saved to `backend/logs/results.csv`
- [ ] Models download successfully (check `.cache/huggingface/`)

---

## 🔍 Troubleshooting

### Issue: PowerShell Execution Policy
**Error**: `cannot be loaded because running scripts is disabled`

**Fix**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Port 8000 Already in Use
**Fix**: Change port in `run_server.ps1`:
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Issue: Models Not Downloading
- Check internet connection
- Verify Hugging Face Hub access
- First download can take 5-10 minutes
- Models are cached in `.cache/huggingface/`

### Issue: API Key Authentication Fails
- Make sure `$env:API_KEY` is set in the same PowerShell session
- Check that API key matches in requests
- If `API_KEY` is not set, server runs in dev mode (no auth required)

### Issue: Import Errors
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version: `python --version` (should be 3.10+)

---

## 📝 Expected First Run Behavior

1. **Virtual Environment**: Created automatically
2. **Dependencies**: Installed from `requirements.txt`
3. **Models**: Downloaded on first API call (not at startup)
4. **Logs**: CSV file created in `backend/logs/`
5. **Server**: Starts on http://localhost:8000

---

## 🚀 Ready for Deployment

Once all tests pass:
- ✅ Backend is production-ready
- ✅ All endpoints working
- ✅ Metrics collecting
- ✅ Logs saving
- ✅ Frontend integrated

**Next Steps:**
1. Set production API key
2. Configure MongoDB (optional)
3. Deploy to Render/AWS/GCP
4. Update frontend API base URL
5. Test in production environment

---

## 📞 Support

If you encounter issues:
1. Check `backend/logs/results.csv` for errors
2. Check server console output
3. Verify all dependencies installed
4. Test individual endpoints with curl
5. Check API documentation at `/docs`

---

## 🎯 Quick Commands Reference

```powershell
# Start server
cd backend
.\run_server.ps1

# Test API
cd backend
.\test_api.ps1

# Manual test
curl http://localhost:8000/
curl -X POST "http://localhost:8000/api/analyze/text" -H "x-api-key: test_secret_key_123" -H "Content-Type: application/x-www-form-urlencoded" -d "text=test"

# Check metrics
curl http://localhost:8000/metrics

# View logs
cat backend/logs/results.csv
```

---

**Ready to deploy! 🚀**

