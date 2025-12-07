# Quick Start Guide

## Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python run.py

# Open in browser
# http://localhost:8000
```

## Run with Docker

```bash
# Build image
docker build -t bank-converter .

# Run container
docker run -p 8000:8000 bank-converter

# Open in browser
# http://localhost:8000
```

## Test the API

```bash
# Health check
curl http://localhost:8000/health

# Convert PDF to CSV
curl -X POST "http://localhost:8000/convert?bank=axis" \
     -F "file=@your_statement.pdf" \
     --output converted.csv
```

## Supported Banks
- axis (Axis Bank)
- hdfc (HDFC Bank)
- icici (ICICI Bank)
- sbi (State Bank of India)

