"""Library Search API: the application entry point.

Run from the project root (the folder that contains app/):
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI

from app.routers import books

app = FastAPI(title="Library Search API")

app.include_router(books.router, prefix="/books", tags=["books"])
