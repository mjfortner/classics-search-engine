from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from .routers import search
from .database.db import init_db, get_passage_count

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Classical Texts Search Engine",
    description="A scholarly search engine for Greek and Roman classical texts",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(search.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    count = get_passage_count()
    print(f"Database initialized with {count} passages")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Classical Texts Search Engine API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }
