import os
import logging
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException, status

# Load environment configuration from .env file
load_dotenv()
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .db import init_db
from .routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("phishguard")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables on startup
    logger.info("Initializing PhishGuard database...")
    init_db()
    yield
    logger.info("Shutting down PhishGuard backend...")


app = FastAPI(
    title="PhishGuard API",
    description="Intelligent user-driven phishing detection service",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS from environment variable
cors_env = os.getenv("CORS_ORIGINS", "")
origins = [origin.strip() for origin in cors_env.split(",") if origin.strip()]

if origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

# Include main router
app.include_router(router)

# Mount frontend static build if available (supports unified single-service deployment)
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
frontend_root = frontend_dist.resolve()
frontend_index = frontend_root / "index.html"
if frontend_index.is_file():
    if (frontend_dist / "assets").exists():
        app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        target_file = (frontend_root / full_path).resolve()
        try:
            target_file.relative_to(frontend_root)
        except ValueError:
            return FileResponse(frontend_index)
        if target_file.is_file():
            return FileResponse(target_file)
        return FileResponse(frontend_index)


# Consistent JSON error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    error_messages = []
    for err in exc.errors():
        field = " -> ".join(str(loc) for loc in err.get("loc", []))
        msg = err.get("msg", "Invalid value")
        error_messages.append(f"{field}: {msg}")
    detail_str = "; ".join(error_messages) if error_messages else "Request validation failed"
    return JSONResponse(
        status_code=422,
        content={"detail": detail_str},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Log securely without printing user inputs or stack traces to client
    logger.error("Internal server error: %s", type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal error occurred while processing the request."},
    )
