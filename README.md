# # Bank Statement PDF to CSV Converter - FastAPI Application

A production-ready FastAPI web application that converts bank statement PDFs to CSV format with automatic file cleanup and Docker support.

## 🌟 Features

- 🌐 **Modern Web Interface**: User-friendly HTML interface with drag-and-drop support
- 🏦 **Multi-Bank Support**: Works with Axis, HDFC, ICICI, and SBI bank statements
- 📄 **Smart PDF Processing**: Handles multi-line descriptions and complex table structures
- 🔄 **Automatic Download**: CSV files are automatically downloaded after conversion
- 🧹 **Auto Cleanup**: Temporary files are automatically deleted after processing
- 🐳 **Docker Ready**: Containerized for easy deployment
- ☁️ **Deploy on Render**: Ready for cloud deployment with minimal configuration
- 🚀 **RESTful API**: Clean API endpoints for integration

## 📁 Project Structure

```
AI project 2/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application & routes
│   ├── models/
│   │   ├── __init__.py
│   │   └── enums.py              # Bank and strategy enums
│   ├── services/
│   │   ├── __init__.py
│   │   └── pdf_converter.py      # PDF to CSV conversion logic
│   └── static/
│       └── index.html            # Web interface
├── run.py                         # Application entry point
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker configuration
├── .dockerignore                 # Docker ignore patterns
└── README.md                      # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Java Runtime Environment (required for tabula-py)

### Local Installation

1. **Clone or download the project**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python run.py
   ```

4. **Access the web interface**
   - Open your browser and go to: `http://localhost:8000`
   - Upload your PDF bank statement
   - Select your bank
   - Click "Convert to CSV"
   - The CSV file will be automatically downloaded

### Docker Installation

1. **Build the Docker image**
   ```bash
   docker build -t bank-statement-converter .
   ```

2. **Run the container**
   ```bash
   docker run -p 8000:8000 bank-statement-converter
   ```

3. **Access at** `http://localhost:8000`

## 🌐 Deployment on Render

### Option 1: Using Docker (Recommended)

1. Push your code to GitHub
2. Create a new **Web Service** on [Render](https://render.com)
3. Connect your repository
4. Select **Docker** as the environment
5. Render will automatically detect the Dockerfile and deploy

### Option 2: Using Python

1. Push your code to GitHub
2. Create a new **Web Service** on Render
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python run.py`
4. Deploy!

**Note**: Make sure to install Java in the build phase for Render if not using Docker.

## 📚 API Documentation

### Endpoints

#### `GET /`
Serves the web interface for file upload.

**Response**: HTML page

---

#### `POST /convert?bank={bank_name}`
Converts uploaded PDF bank statement to CSV.

**Parameters**:
- `bank` (query): Bank name - `axis`, `hdfc`, `icici`, or `sbi`
- `file` (form-data): PDF file to convert

**Response**: CSV file download

**Example**:
```bash
curl -X POST "http://localhost:8000/convert?bank=axis" \
     -F "file=@statement.pdf" \
     --output statement.csv
```

---

#### `GET /health`
Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "message": "Bank Statement Converter API is running"
}
```

## 🏦 Supported Banks

| Bank | Code | Status |
|------|------|--------|
| Axis Bank | `axis` | ✅ Supported |
| HDFC Bank | `hdfc` | ✅ Supported |
| ICICI Bank | `icici` | ✅ Supported |
| State Bank of India | `sbi` | ✅ Supported |

## 🔧 Configuration

### Environment Variables

- `PORT`: Server port (default: `8000`)

### Customization

To add support for more banks:

1. Update `app/models/enums.py` - Add new bank enum
2. Update `app/services/pdf_converter.py` - Add bank-specific keywords and merge strategy
3. Update `app/static/index.html` - Add bank option in dropdown

## 📝 How It Works

1. **Upload**: User uploads PDF via web interface
2. **Processing**: 
   - PDF is saved temporarily
   - tabula-py extracts tables from PDF
   - Multi-line descriptions are merged intelligently
   - Data is structured into CSV format
3. **Download**: CSV file is sent to user
4. **Cleanup**: Both PDF and CSV files are deleted automatically

## 🛠️ Technology Stack

- **Framework**: FastAPI
- **PDF Processing**: tabula-py (uses Apache PDFBox via JPype)
- **Data Processing**: pandas, numpy
- **Server**: Uvicorn (ASGI server)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Containerization**: Docker

## 📄 File Cleanup

The application implements automatic file cleanup:
- Temporary files are stored in the system's temp directory
- Files are deleted immediately after the CSV is downloaded (using BackgroundTasks)
- On application shutdown, any remaining temp files are cleaned up
- No files persist after processing

## 🐛 Troubleshooting

### Error: "tabula-py requires Java"
**Solution**: Install Java Runtime Environment (JRE) or Java Development Kit (JDK)
- Windows: Download from [java.com](https://www.java.com/)
- Linux: `sudo apt-get install default-jre`
- Mac: `brew install openjdk`

### Error: Port already in use
**Solution**: Change the port in `run.py` or set the `PORT` environment variable
```bash
PORT=8080 python run.py
```

### Error: No transactions found
**Solution**: 
- Ensure you selected the correct bank
- Check if the PDF is a standard bank statement
- The PDF might have a different format than expected

## 📊 Example Usage

```python
# Using the API with Python requests
import requests

url = "http://localhost:8000/convert?bank=axis"
files = {'file': open('bank_statement.pdf', 'rb')}

response = requests.post(url, files=files)

if response.status_code == 200:
    with open('output.csv', 'wb') as f:
        f.write(response.content)
    print("Conversion successful!")
```

## 🤝 Contributing

To extend this project:
1. Add more bank support in the enums
2. Improve PDF parsing algorithms
3. Add more output formats (Excel, JSON)
4. Implement batch processing

## 📄 License

This project is provided as-is for educational and personal use.

## ⚠️ Security Notes

- Files are automatically cleaned up after processing
- No data is stored or logged
- Use HTTPS in production
- Consider adding authentication for production deployment

## 🎯 Future Enhancements

- [ ] Support for more banks
- [ ] Excel output format
- [ ] Batch file processing
- [ ] Transaction categorization
- [ ] OCR support for scanned PDFs
- [ ] Email delivery option
- [ ] REST API authentication

---

**Made with ❤️ for easy bank statement processing**

Converts bank statement PDFs to CSV format with intelligent multi-line description handling.

## Installation

Install required packages:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py                          # Auto-detect and convert first PDF found
python main.py statement.pdf            # Convert specific PDF
python main.py input.pdf output.csv     # Custom output filename
```

## Features

✓ **Automatically detects column headers** from your PDF  
✓ **Intelligently handles multi-line descriptions** - Reconstructs split narrations  
✓ **Handles combined data extraction** - PDFs where multiple transactions are merged  
✓ **Supports different date formats** - DD/MM/YYYY, DD/MM/YY, and more  
✓ **Works with different bank formats** - Adapts to your statement structure  

## How It Works

This converter handles a common PDF extraction challenge where pdfplumber extracts tables with multiple transactions combined into single rows with newline separators. The script:

1. Detects when data is combined (looks for `\n` in cells)
2. Uses reference numbers as anchors (they have 1 value per transaction)
3. Intelligently splits narrations by detecting transaction boundaries (e.g., "UPI-", "ACH", "IMPS-")
4. Reconstructs each transaction as a separate row
5. Maintains all column data with proper alignment

## Requirements

- Python 3.8+
- pdfplumber (for PDF parsing)
- pandas (for CSV creation)

Install all dependencies with: `pip install -r requirements.txt`

## Output

The converted CSV will have the same columns as your PDF statement, such as:
- Date
- Narration (complete transaction description)
- Reference Number
- Value Date  
- Withdrawal Amount
- Deposit Amount
- Closing Balance

**Note:** Due to PDF text extraction limitations, some narrations may have slight spacing differences compared to the original PDF, but all data will be preserved.

