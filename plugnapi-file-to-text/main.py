from fastapi import FastAPI, UploadFile, File, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from utils import extract_pdf, extract_docx, extract_txt
from database import init_db, log_usage, get_monthly_usage

app = FastAPI(
    title="PlugNAPI – File to Text API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# CONFIG
# -----------------------------
FREE_MONTHLY_LIMIT = 50
MAX_FILE_SIZE_MB = 10

VALID_API_KEYS = {
    "plugnapi_test_123",
    "plugnapi_demo_456"
}

# -----------------------------
# INIT DB
# -----------------------------
init_db()

def verify_api_key(api_key: Optional[str]):
    if not api_key or api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key"
        )

def enforce_monthly_limit(api_key: str):
    usage = get_monthly_usage(api_key)
    if usage >= FREE_MONTHLY_LIMIT:
        raise HTTPException(
            status_code=429,
            detail=f"Monthly limit reached ({FREE_MONTHLY_LIMIT} files). Upgrade required."
        )

def enforce_file_size(file_bytes: bytes):
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max allowed size is {MAX_FILE_SIZE_MB}MB."
        )

# -----------------------------
# FILE → TEXT ENDPOINT
# -----------------------------
@app.post("/v1/file-to-text")
async def file_to_text(
    file: UploadFile = File(...),
    x_api_key: Optional[str] = Header(None)
):
    verify_api_key(x_api_key)
    enforce_monthly_limit(x_api_key)

    filename = file.filename.lower()
    file_bytes = await file.read()

    enforce_file_size(file_bytes)

    try:
        if filename.endswith(".pdf"):
            text, pages, warnings = extract_pdf(file_bytes)
            log_usage(x_api_key, "pdf", pages)
            return {
                "status": "success" if text else "partial",
                "file_type": "pdf",
                "pages": pages,
                "text": text,
                "warnings": warnings
            }

        elif filename.endswith(".docx"):
            text = extract_docx(file_bytes)
            log_usage(x_api_key, "docx", None)
            return {
                "status": "success",
                "file_type": "docx",
                "pages": None,
                "text": text,
                "warnings": []
            }

        elif filename.endswith(".txt"):
            text = extract_txt(file_bytes)
            log_usage(x_api_key, "txt", None)
            return {
                "status": "success",
                "file_type": "txt",
                "pages": None,
                "text": text,
                "warnings": []
            }

        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except HTTPException:
        raise
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
