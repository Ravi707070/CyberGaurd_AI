# CyberGuard AI – AI-Powered Content Moderation REST API

A FastAPI-based backend microservice for multi-modal content moderation with pretrained Hugging Face models.

## Features

- **Text Analysis**: Detect cyberbullying, harassment, or spam in text posts
- **Image Analysis**: Detect offensive, bullying, or hateful content in images
- **Video Analysis**: Detect deepfake or manipulated videos
- **Ad Moderation**: Detect harmful or misleading ad content
- **Prometheus Metrics**: Real-time monitoring and metrics
- **MongoDB Logging**: Optional MongoDB integration for log storage
- **API Key Authentication**: Secure API access via header authentication

## Quick Start

### Prerequisites

- Python 3.10+
- pip
- (Optional) MongoDB for advanced logging

### Installation

1. **Clone the repository and navigate to backend:**

```bash
cd backend
```

2. **Create virtual environment:**

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# Linux/Mac:
source .venv/bin/activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Set environment variables:**

```bash
# Windows PowerShell:
$env:API_KEY="your_secret_key"
# Linux/Mac:
export API_KEY="your_secret_key"
```

5. **Run the server:**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000`

## API Endpoints

All endpoints require API key authentication via `x-api-key` header (unless `API_KEY` environment variable is not set).

### 1. Analyze Text

**Endpoint:** `POST /api/analyze/text`

**Request:**
- Content-Type: `application/x-www-form-urlencoded`
- Header: `x-api-key: your_secret_key`
- Body: `text=<text_content>`

**Example:**

```bash
curl -X POST "http://localhost:8000/api/analyze/text" \
  -H "x-api-key: your_secret_key" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "text=You are terrible"
```

**Response:**
```json
{
  "label": "toxic",
  "confidence": 0.96
}
```

### 2. Analyze Image

**Endpoint:** `POST /api/analyze/image`

**Request:**
- Content-Type: `multipart/form-data`
- Header: `x-api-key: your_secret_key`
- Body: `file=<image_file>`

**Example:**

```bash
curl -X POST "http://localhost:8000/api/analyze/image" \
  -H "x-api-key: your_secret_key" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@image.jpg"
```

**Response:**
```json
{
  "label": "offensive_image",
  "confidence": 0.92
}
```

### 3. Analyze Video

**Endpoint:** `POST /api/analyze/video`

**Request:**
- Content-Type: `multipart/form-data`
- Header: `x-api-key: your_secret_key`
- Body: `file=<video_file>`

**Example:**

```bash
curl -X POST "http://localhost:8000/api/analyze/video" \
  -H "x-api-key: your_secret_key" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@video.mp4"
```

**Response:**
```json
{
  "label": "deepfake_detected",
  "confidence": 0.88
}
```

### 4. Moderate Ad

**Endpoint:** `POST /api/moderate/ad`

**Request:**
- Content-Type: `application/json`
- Header: `x-api-key: your_secret_key`
- Header: `x-mode: standard` (optional: `standard`, `strict`, `paranoid`)
- Body:
```json
{
  "text": "optional text content",
  "image_base64": "optional base64 encoded image",
  "url": "optional URL to check",
  "signals": {
    "domain": "example.com",
    "element_size": "300x250"
  }
}
```

**Example:**

```bash
curl -X POST "http://localhost:8000/api/moderate/ad" \
  -H "x-api-key: your_secret_key" \
  -H "x-mode: strict" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Sponsored offer",
    "url": "https://ads.example.com/promo"
  }'
```

**Response:**
```json
{
  "action": "block",
  "reason": "Detected text_analysis, url_pattern with confidence 0.85",
  "label": "offensive",
  "confidence": 0.85
}
```

### 5. Prometheus Metrics

**Endpoint:** `GET /metrics`

**Example:**

```bash
curl http://localhost:8000/metrics
```

**Metrics Available:**
- `cyberguard_requests_total`: Total number of requests by endpoint and method
- `cyberguard_blocked_content_total`: Total blocked content by type and label
- `cyberguard_inference_seconds`: Inference time histogram by content type
- `cyberguard_last_moderation_timestamp`: Last successful moderation timestamp

## Docker Deployment

### Build Docker Image

```bash
cd backend
docker build -t cyberguard-backend .
```

### Run Docker Container

```bash
docker run -d \
  -p 8000:8000 \
  -e API_KEY=your_secret_key \
  --name cyberguard-backend \
  cyberguard-backend
```

## Pretrained Models

The service uses the following pretrained Hugging Face models:

- **Text Detection**: `unitary/toxic-bert` - https://huggingface.co/unitary/toxic-bert
- **Image Detection**: `openai/clip-vit-base-patch32` + EasyOCR - https://huggingface.co/openai/clip-vit-base-patch32
- **Deepfake Detection**: `prithivMLmods/deepfake-detector-model-v1` - https://huggingface.co/prithivMLmods/deepfake-detector-model-v1

Models are automatically downloaded on first use and cached locally.

## Logging

### CSV Logging

Logs are saved to `backend/logs/results.csv` with the following columns:
- `timestamp`: ISO format timestamp
- `content_type`: text, image, video, or ad
- `label`: Detection label (toxic, safe, offensive_image, deepfake_detected, etc.)
- `confidence`: Confidence score (0.0 to 1.0)
- `mode`: Moderation mode (standard, strict, paranoid)
- `source_url`: Source URL if provided
- `reasons`: Comma-separated list of detection reasons

Logs are appended to the CSV file with each API request. The file is created automatically if it doesn't exist.

## Monitoring

### Prometheus Integration

The service exposes Prometheus metrics at `/metrics`. You can scrape these metrics using Prometheus and visualize them with Grafana.

### Key Metrics

- **Request Rate**: Monitor API usage and load
- **Blocked Content**: Track moderation effectiveness
- **Inference Time**: Monitor performance and latency
- **Last Moderation**: Track service activity

## Deployment

### Render

1. Create a new Web Service
2. Connect your repository
3. Set build command: `pip install -r backend/requirements.txt`
4. Set start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables: `API_KEY`

### AWS EC2

1. Launch EC2 instance
2. Install Python 3.10+ and dependencies
3. Clone repository
4. Set environment variables
5. Run with systemd or supervisor
6. Configure security groups for port 8000

### GCP Cloud Run

1. Build and push Docker image to Container Registry
2. Deploy to Cloud Run
3. Set environment variables
4. Configure port 8000

## API Key Security

- Set a strong `API_KEY` environment variable
- Never commit API keys to version control
- Use environment variables or secret management services
- Rotate API keys periodically

## Troubleshooting

### Models Not Downloading

- Check internet connection
- Verify Hugging Face Hub access
- Check disk space (models can be several GB)

### High Memory Usage

- Models are loaded into memory on first use
- Consider using GPU for faster inference
- Monitor memory usage with Prometheus metrics

## Contributors

- [Ravi707070 — D Ravi Kiran](https://github.com/Ravi707070)
- [Prem0100](https://github.com/Prem0100)
- [danny0611](https://github.com/danny0611)

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please open an issue on the GitHub repository.
