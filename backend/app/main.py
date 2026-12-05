
import os
import secrets
import sqlite3

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import (
    Depends,
    FastAPI,
    File,
    Header,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


BASE_DIR = Path(__file__).resolve().parents[1]
UPLOADS_DIR = BASE_DIR / "uploads"

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")

UPLOAD_TOKEN = os.getenv("UPLOAD_TOKEN")

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://127.0.0.1:5500,http://localhost:5500",
)

origins = [
    origin.strip()
    for origin in cors_origins.split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.database import init_db

    init_db()

    yield


app = FastAPI(
    title="MOSCOW: 1941",
    description="Backend исторического образовательного проекта",
    version="1.0.0",
    docs_url="/api/v1/docs",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOADS_DIR)),
    name="uploads",
)


def verify_upload_token(
    x_upload_token: str | None = Header(default=None),
):
    if not UPLOAD_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Upload token is not configured",
        )

    if not x_upload_token or not secrets.compare_digest(
        x_upload_token,
        UPLOAD_TOKEN,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing upload token",
        )


@app.get("/api/health", tags=["Service"])
def health_check():
    return {
        "status": "ok",
        "service": "moscow-1941-backend",
        "version": "1.0.0",
    }


@app.post(
    "/api/v1/media",
    tags=["Media"],
    status_code=status.HTTP_201_CREATED,
)
def upload_media(
    request: Request,
    file: UploadFile = File(...),
    _: None = Depends(verify_upload_token),
):
    from app.storage import save_upload
    from app.database import add_media

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    try:
        saved_file = save_upload(
            file.file,
            file.filename,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file",
        ) from exc

    try:
        media_record = add_media(
            original_name=file.filename,
            stored_name=saved_file["stored_name"],
            mime_type=saved_file["mime_type"],
            size_bytes=saved_file["size_bytes"],
        )

    except sqlite3.Error as exc:
        stored_path = UPLOADS_DIR / saved_file["stored_name"]

        try:
            stored_path.unlink(missing_ok=True)
        except OSError:
            pass

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save media metadata",
        ) from exc

    return {
        "id": media_record["id"],
        "original_name": media_record["original_name"],
        "mime_type": media_record["mime_type"],
        "size_bytes": media_record["size_bytes"],
        "created_at": media_record["created_at"],
        "url": str(
            request.url_for(
                "uploads",
                path=media_record["stored_name"],
            )
        ),
    }


@app.get("/api/v1/media", tags=["Media"])
def get_media(request: Request):
    from app.database import list_media

    try:
        media_records = list_media()

    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve media",
        ) from exc

    items = []

    for record in media_records:
        items.append({
            "id": record["id"],
            "original_name": record["original_name"],
            "mime_type": record["mime_type"],
            "size_bytes": record["size_bytes"],
            "created_at": record["created_at"],
            "url": str(
                request.url_for(
                    "uploads",
                    path=record["stored_name"],
                )
            ),
        })

    return {
        "count": len(items),
        "items": items,
    }

@app.on_event("startup")
def startup():
    from app.database import init_db
    init_db()