"""Books router: search a small library with path and query parameters.

main.py adds the "/books" prefix and the "books" tag when it includes this
router, so the paths below are relative to /books.
"""

from enum import Enum
from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

router = APIRouter()


class SortField(str, Enum):
    """The only fields that results can be sorted by."""

    TITLE = "title"
    AUTHOR = "author"
    RATING = "rating"
    YEAR = "year"


class Book(BaseModel):
    """One book in the library."""

    id: int
    title: str
    author: str
    genre: str
    rating: float
    year: int
    available: bool


# In-memory author directory: author_id -> the author's name as written in BOOKS.
AUTHORS = {
    1: "George Orwell",
    2: "Jane Austen",
    3: "J.R.R. Tolkien",
    4: "Agatha Christie",
    5: "Frank Herbert",
}

# Sample data. The ratings and availability are made up.
BOOKS = [
    Book(id=1, title="1984", author="George Orwell",
         genre="Dystopian", rating=4.7, year=1949, available=True),
    Book(id=2, title="Animal Farm", author="George Orwell",
         genre="Satire", rating=4.3, year=1945, available=False),
    Book(id=3, title="Pride and Prejudice", author="Jane Austen",
         genre="Romance", rating=4.6, year=1813, available=True),
    Book(id=4, title="Emma", author="Jane Austen",
         genre="Romance", rating=4.0, year=1815, available=True),
    Book(id=5, title="The Hobbit", author="J.R.R. Tolkien",
         genre="Fantasy", rating=4.8, year=1937, available=True),
    Book(id=6, title="The Fellowship of the Ring", author="J.R.R. Tolkien",
         genre="Fantasy", rating=4.9, year=1954, available=False),
    Book(id=7, title="The Two Towers", author="J.R.R. Tolkien",
         genre="Fantasy", rating=4.7, year=1954, available=True),
    Book(id=8, title="And Then There Were None", author="Agatha Christie",
         genre="Mystery", rating=4.6, year=1939, available=False),
    Book(id=9, title="Murder on the Orient Express", author="Agatha Christie",
         genre="Mystery", rating=4.5, year=1934, available=True),
    Book(id=10, title="Death on the Nile", author="Agatha Christie",
         genre="Mystery", rating=4.1, year=1937, available=True),
    Book(id=11, title="Dune", author="Frank Herbert",
         genre="Science Fiction", rating=4.4, year=1965, available=True),
    Book(id=12, title="Dune Messiah", author="Frank Herbert",
         genre="Science Fiction", rating=3.8, year=1969, available=False),
]


# The path is "" and not "/", so the URL is exactly /books.
@router.get("")
def search_books(
    genre: Optional[str] = None,
    min_rating: Annotated[float, Query(ge=0.0, le=5.0)] = 0.0,
    sort_by: Optional[SortField] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> list[Book]:
    """Search the books: filter first, then sort (ascending), then apply the limit."""
    results = [book for book in BOOKS if book.rating >= min_rating]
    if genre:
        results = [book for book in results if book.genre.lower() == genre.lower()]
    if sort_by:
        results.sort(key=lambda book: getattr(book, sort_by.value))
    return results[:limit]


@router.get("/authors/{author_id}/books")
def list_books_by_author(author_id: int) -> list[Book]:
    """List all books by one author, or a 404 if the author is not in the directory."""
    author = AUTHORS.get(author_id)
    if author is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Author not found"
        )
    return [book for book in BOOKS if book.author == author]


@router.get("/{book_id}")
def get_book(book_id: int) -> Book:
    """Get one book by its ID, or a 404 if it does not exist."""
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
