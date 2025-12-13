import uuid
from fastapi import FastAPI, File, UploadFile, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import tempfile
from pypdf import PdfReader
from .services.pdf_converter import PDFConverter
from .models.enums import BankEnum

app = FastAPI(
    title="Bank Statement PDF to CSV Converter",
    description="Convert bank statement PDFs to CSV format",
    version="1.0.0"
)

# Mount static files
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Create temp directory if it doesn't exist
TEMP_DIR = Path(tempfile.gettempdir()) / "bank_statement_converter"
TEMP_DIR.mkdir(exist_ok=True)


def cleanup_files(*file_paths):
    """Clean up temporary files"""
    for file_path in file_paths:
        try:
            if file_path and Path(file_path).exists():
                Path(file_path).unlink()
        except Exception as e:
            print(f"Error cleaning up {file_path}: {e}")


def check_pdf_encryption(pdf_path: str, password: str = None) -> tuple[bool, bool, str]:
    """
    Check if PDF is encrypted and validate password if provided

    Returns:
        tuple: (is_encrypted, is_valid_password, error_message)
        - is_encrypted: True if PDF is encrypted
        - is_valid_password: True if password is correct or PDF is not encrypted
        - error_message: Error message if any
    """
    try:
        reader = PdfReader(pdf_path)

        # Check if PDF is encrypted
        if reader.is_encrypted:
            try:
                if reader.decrypt(''):
                    return False, True, ""
                if password:
                    # Try to decrypt with provided password
                    if reader.decrypt(password):
                        return True, True, ""
                    else:
                        return True, False, "Invalid password provided"

                else:
                    return True, False, "PDF is password protected. Please provide the password"
            except Exception as e:
                return True, False, f"Failed to decrypt PDF: {str(e)}"

        # PDF is not encrypted
        return False, True, ""

    except Exception as e:
        return False, False, f"Error reading PDF: {str(e)}"


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    html_file = static_dir / "index.html"
    with open(html_file, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/convert")
async def convert_pdf_to_csv(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    bank: str = Query(..., description="Bank name (axis, hdfc, icici, sbi)"),
    password: str = Query(None, description="Password for encrypted PDF")
):
    """
    Convert uploaded PDF bank statement to CSV

    - **file**: PDF file to convert
    - **bank**: Bank name (axis, hdfc, icici, sbi)
    - **password**: Password for encrypted PDF (optional)
    """
    # Validate bank name
    valid_banks = [b.value for b in BankEnum]
    if bank.lower() not in valid_banks:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid bank name. Must be one of: {', '.join(valid_banks)}"
        )

    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # Generate unique filenames
    unique_id = str(uuid.uuid4())
    pdf_path = TEMP_DIR / f"{unique_id}_input.pdf"
    csv_path = TEMP_DIR / f"{unique_id}_output.csv"

    try:
        # Save uploaded PDF
        with open(pdf_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # Check if PDF is encrypted
        is_encrypted, is_valid_password, error_message = check_pdf_encryption(str(pdf_path), password)

        if is_encrypted and not is_valid_password:
            cleanup_files(str(pdf_path))
            raise HTTPException(status_code=400, detail=error_message)

        if not is_encrypted:
            password = None  # No password needed for unencrypted PDFs

        # Convert PDF to CSV
        converter = PDFConverter(bank_name=bank.lower())
        success, message = converter.convert_pdf_to_csv(str(pdf_path), password, str(csv_path))

        if not success:
            raise HTTPException(status_code=500, detail=message)

        # Schedule cleanup of both PDF and CSV files after response is sent
        background_tasks.add_task(cleanup_files, str(pdf_path), str(csv_path))

        # Return CSV file
        return FileResponse(
            path=str(csv_path),
            media_type="text/csv",
            filename=f"{Path(file.filename).stem}_converted.csv"
        )

    except HTTPException as he:
        raise he

    except Exception as e:
        # Clean up files in case of error
        print(str(e))
        cleanup_files(str(pdf_path), str(csv_path))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Bank Statement Converter API is running"}


@app.on_event("shutdown")
async def cleanup_temp_files():
    """Clean up temporary files on shutdown"""
    try:
        for file in TEMP_DIR.glob("*"):
            try:
                file.unlink()
            except:
                pass
    except:
        pass

