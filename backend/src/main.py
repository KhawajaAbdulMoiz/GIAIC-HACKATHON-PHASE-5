from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from api.task_routes import router as task_router
from api.user_routes import router as user_router
from utils.monitoring_config import CONFIG
from utils.logging import setup_logging
from database.session import create_db_and_tables
from middleware.error_handler import ErrorHandlingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for startup and shutdown events
    """
    # Startup
    print("Starting up the Todo Chatbot API...")
    
    # Setup logging
    setup_logging(
        log_level=CONFIG["logging"]["level"],
        log_file=CONFIG["logging"]["handlers"]["file"]["filename"] if CONFIG["logging"]["handlers"]["file"]["enabled"] else None
    )
    
    # Create database tables
    create_db_and_tables()
    
    yield
    
    # Shutdown
    print("Shutting down the Todo Chatbot API...")


# Create FastAPI app with configuration
app = FastAPI(
    title="Todo Chatbot API",
    description="API for the Cloud-Native Todo Chatbot application with advanced features",
    version="1.0.0",
    contact={
        "name": "Todo Chatbot Team",
        "url": "https://github.com/todo-chatbot",
        "email": "support@todo-chatbot.example.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add error handling middleware
app.add_middleware(ErrorHandlingMiddleware)

# Include API routers
app.include_router(task_router)
app.include_router(user_router)

# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the service is running
    """
    return {
        "status": "healthy",
        "service": "Todo Chatbot Backend API",
        "version": "1.0.0"
    }

# Root endpoint
@app.get("/")
async def root():
    """
    Root endpoint providing basic information about the API
    """
    return {
        "message": "Welcome to the Todo Chatbot API",
        "version": "1.0.0",
        "documentation": "/docs",
        "redoc": "/redoc"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("ENVIRONMENT") == "development"
    )