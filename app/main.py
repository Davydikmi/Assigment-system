import os
import logging
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware
from app.config import config
from app.database import init_db
from app.middleware import LoggingMiddleware
from app.routes import auth_router, auth_api_router, submissions_router, dashboard_router, teacher_router, student_router, blockchain_router
from app.blockchain import Blockchain
from app.services import BlockchainService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=config.Settings.app_name,
    version=config.Settings.app_version,
    description="A blockchain-based student work submission system"
)

# Add CORS middleware (production-restricted)
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

# Session middleware for cookie-based sessions
app.add_middleware(
    SessionMiddleware,
    secret_key=config.SECRET_KEY,
    session_cookie=config.SESSION_COOKIE_NAME,
    same_site="lax",
    https_only=os.getenv("HTTPS_ONLY", "false").lower() == "true",
)

# Add logging middleware (must be added last to be first in the chain)
app.add_middleware(LoggingMiddleware)

# Mount static files
static_path = config.STATIC_FOLDER
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Configure templates
templates_path = config.TEMPLATES_FOLDER
templates = Jinja2Templates(directory=templates_path)

# Initialize blockchain
blockchain = Blockchain()
blockchain_service = BlockchainService(blockchain)

# Include routers
app.include_router(auth_router)
app.include_router(auth_api_router)
app.include_router(submissions_router)
app.include_router(dashboard_router)
app.include_router(teacher_router)
app.include_router(student_router)
app.include_router(blockchain_router)


# Global exception handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 Not Found"""
    logger.warning(f"404 Not Found: {request.url}")
    return templates.TemplateResponse(
        "errors/404.html",
        {"request": request},
        status_code=404
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return templates.TemplateResponse(
        "errors/500.html",
        {"request": request, "error": str(exc) if os.getenv("DEBUG", "false").lower() == "true" else "Internal Server Error"},
        status_code=500
    )


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    try:
        init_db()
        logger.info("✓ Database initialized")
        logger.info("✓ Blockchain initialized")
        logger.info(f"✓ App running at http://localhost:8000")
    except Exception as e:
        logger.error(f"Startup error: {str(e)}", exc_info=True)
        raise


@app.get("/")
async def root(request: Request):
    """Render home page"""
    try:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "user": request.session.get("user")}
        )
    except Exception as e:
        logger.error(f"Error rendering home page: {str(e)}", exc_info=True)
        raise


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        return {
            "status": "healthy",
            "blockchain_valid": blockchain_service.verify_chain(),
            "chain_length": len(blockchain.get_all_blocks())
        }
    except Exception as e:
        logger.error(f"Health check error: {str(e)}", exc_info=True)
        return {
            "status": "unhealthy",
            "error": str(e)
        }, 500


@app.get("/blockchain/info")
async def blockchain_info():
    """Get blockchain information"""
    try:
        all_blocks = blockchain.get_all_blocks()
        return {
            "chain_length": len(all_blocks),
            "is_valid": blockchain_service.verify_chain(),
            "latest_block_hash": all_blocks[-1].hash if all_blocks else None,
        }
    except Exception as e:
        logger.error(f"Blockchain info error: {str(e)}", exc_info=True)
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/blockchain/chain")
async def get_blockchain():
    """Get full blockchain data"""
    try:
        return {
            "chain": [block.to_dict() for block in blockchain.get_all_blocks()],
            "is_valid": blockchain_service.verify_chain(),
        }
    except Exception as e:
        logger.error(f"Get blockchain error: {str(e)}", exc_info=True)
        return JSONResponse({"error": str(e)}, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "false").lower() == "true"
    )
