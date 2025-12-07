# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies required for tabula-py and PDF processing
RUN apt-get update && apt-get install -y \
    default-jre \
    default-jdk \
    ghostscript \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY run.py .

# Create temp directory
RUN mkdir -p /tmp/bank_statement_converter

# Expose port (Render will set the PORT environment variable)
EXPOSE 8000

# Run the application
CMD ["python", "run.py"]

