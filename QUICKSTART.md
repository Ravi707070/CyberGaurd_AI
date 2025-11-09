# Quick Start Guide - CyberGuard AI

## 🚀 Local Testing (Windows PowerShell)

### Step 1: Set API Key
```powershell
$env:API_KEY = "your_secret_key_here"
```

### Step 2: Start Backend Server
```powershell
cd backend
.\run_server.ps1
```

The server will:
- Create virtual environment (if not exists)
- Install all dependencies
- Start FastAPI server on http://localhost:8000

### Step 3: Test the API (in a new terminal)
```powershell
cd backend
.\test_api.ps1
```

Or test manually:
```powershell
# Health check
curl http://localhost:8000/

# Text analysis
curl -X POST "http://localhost:8000/api/analyze/text" `
  -H "x-api-key: your_secret_key" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "text=You are terrible"

# Metrics
curl http://localhost:8000/metrics
```

### Step 4: Open Frontend
Open `frontend/index.html` in your browser and configure:
- API Base: `http://localhost:8000`
- API Key: `your_secret_key`

---

## 🐧 Linux/Mac

### Step 1: Set API Key
```bash
export API_KEY="your_secret_key_here"
```

### Step 2: Make scripts executable
```bash
chmod +x backend/run_server.sh
chmod +x backend/test_api.sh
```

### Step 3: Start Backend Server
```bash
cd backend
./run_server.sh
```

### Step 4: Test the API (in a new terminal)
```bash
cd backend
./test_api.sh
```

---

## 📋 Manual Setup (Alternative)

### 1. Create Virtual Environment
```powershell
# Windows
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/Mac
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Set Environment Variables
```powershell
# Windows PowerShell
$env:API_KEY = "your_secret_key"
$env:MONGODB_URI = "mongodb://localhost:27017/"  # Optional

# Linux/Mac
export API_KEY="your_secret_key"
export MONGODB_URI="mongodb://localhost:27017/"  # Optional
```

### 4. Run Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🧪 Test Endpoints

### 1. Health Check
```bash
curl http://localhost:8000/
```

### 2. Text Analysis
```bash
curl -X POST "http://localhost:8000/api/analyze/text" \
  -H "x-api-key: your_secret_key" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "text=You are terrible"
```

### 3. Image Analysis
```bash
curl -X POST "http://localhost:8000/api/analyze/image" \
  -H "x-api-key: your_secret_key" \
  -F "file=@image.jpg"
```

### 4. Video Analysis
```bash
curl -X POST "http://localhost:8000/api/analyze/video" \
  -H "x-api-key: your_secret_key" \
  -F "file=@video.mp4"
```

### 5. Ad Moderation
```bash
curl -X POST "http://localhost:8000/api/moderate/ad" \
  -H "x-api-key: your_secret_key" \
  -H "x-mode: strict" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sponsored offer", "url": "https://ads.example.com"}'
```

### 6. Metrics
```bash
curl http://localhost:8000/metrics
```

---

## 📊 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## ⚠️ Troubleshooting

### Issue: PowerShell Script Execution Policy
**Error**: `cannot be loaded because running scripts is disabled on this system`

**Solution**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Models Not Downloading
- Check internet connection
- Verify Hugging Face Hub access
- Models are downloaded on first use (can take several minutes)

### Issue: Port Already in Use
**Error**: `Address already in use`

**Solution**: Change port in `run_server.ps1` or `run_server.sh`:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Issue: MongoDB Connection
- MongoDB is optional
- If `MONGODB_URI` is not set, logs will be saved to CSV only
- Service will continue to work without MongoDB

---

## ✅ Pre-Deployment Checklist

- [ ] All endpoints tested locally
- [ ] API key is set and secure
- [ ] Models downloaded successfully
- [ ] Metrics endpoint working
- [ ] Logs directory created
- [ ] Frontend tested with backend
- [ ] Docker image builds successfully (if using Docker)

---

## 🐳 Docker Deployment

### Build Image
```bash
cd backend
docker build -t cyberguard-backend .
```

### Run Container
```bash
docker run -d \
  -p 8000:8000 \
  -e API_KEY=your_secret_key \
  -e MONGODB_URI=mongodb://host.docker.internal:27017/ \
  --name cyberguard-backend \
  cyberguard-backend
```

---

## 📝 Notes

- First run will download models from Hugging Face (can take 5-10 minutes)
- Models are cached locally in `.cache/huggingface/`
- Logs are saved to `backend/logs/results.csv`
- Metrics are available at `/metrics` endpoint
- API documentation is available at `/docs` endpoint

