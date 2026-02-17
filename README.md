# Panchang API Backend

FastAPI backend for the Vedic Panchang Calculator mobile app.

## Setup

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy panchang calculator files
cp /path/to/panchang_calculator.py .
cp /path/to/panchang_elements.py .

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker Deployment

```bash
# Build image
docker build -t panchang-api .

# Run container
docker run -p 8000:8000 panchang-api
```

## API Endpoints

### Health Check
```
GET /
GET /health
```

### Calculate Panchang
```
POST /api/panchang
Content-Type: application/json

{
    "date": "15/02/2026",
    "city": "London",
    "country": "UK"
}
```

### Search Cities
```
GET /api/cities?q=lond&limit=10
```

### Get All Cities
```
GET /api/cities/all
```

### Get City Info
```
GET /api/cities/London?country=UK
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Deployment Options

### Railway.app (Recommended for quick deployment)
1. Connect GitHub repository
2. Railway auto-detects Dockerfile
3. Deploy with one click

### AWS Lambda + API Gateway
1. Use Mangum adapter for FastAPI
2. Deploy as Lambda function
3. Configure API Gateway

### Google Cloud Run
1. Build Docker image
2. Push to Container Registry
3. Deploy to Cloud Run

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| PORT | Server port | 8000 |
| HOST | Server host | 0.0.0.0 |
| LOG_LEVEL | Logging level | info |
