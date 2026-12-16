"""Tests for the books endpoints.

Run from the project root:
    python -m pytest
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.books import AUTHORS, BOOKS

client = TestClient(app)
ALL_BOOKS = [book.model_dump() for book in BOOKS]


def search(query=""):
    response = client.get(f"/books{query}")
    assert response.status_code == 200, response.text
    return response.json()


def titles(books):
    return [book["title"] for book in books]


def assert_404(path, message):
    response = client.get(path)
    assert response.status_code == 404
    assert response.json() == {"detail": message}


def assert_422(path, parameter):
    """A clear validation error is a 422 that names the parameter with the problem."""
    response = client.get(path)
    assert response.status_code == 422, response.text
    assert [error["loc"][-1] for error in response.json()["detail"]] == [parameter]


def test_sample_data_is_complete():
    assert len(BOOKS) >= 10
    assert len({book.id for book in BOOKS}) == len(BOOKS)
    assert {book.author for book in BOOKS} == set(AUTHORS.values())
    assert all(0.0 <= book.rating <= 5.0 for book in BOOKS)


# GET /books/{book_id}


def test_get_one_book():
    response = client.get("/books/5")
    assert response.status_code == 200
    assert response.json() == {
        "id": 5,
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "genre": "Fantasy",
        "rating": 4.8,
        "year": 1937,
        "available": True,
    }


def test_unknown_book_returns_404():
    assert_404("/books/999", "Book not found")


def test_book_id_must_be_an_integer():
    assert_422("/books/abc", "book_id")


# GET /books: genre


@pytest.mark.parametrize("genre", ["fantasy", "Fantasy", "FANTASY"])
def test_genre_ignores_case(genre):
    expected = ["The Hobbit", "The Fellowship of the Ring", "The Two Towers"]
    assert titles(search(f"?genre={genre}")) == expected


def test_genre_with_a_space():
    assert titles(search("?genre=science%20fiction")) == ["Dune", "Dune Messiah"]


@pytest.mark.parametrize("genre", ["cooking", "fan"])
def test_genre_without_a_match_returns_an_empty_list(genre):
    """The whole name has to match, so "fan" does not find Fantasy."""
    assert search(f"?genre={genre}") == []


# GET /books: min_rating


def test_min_rating_includes_the_exact_value():
    expected = ["1984", "The Hobbit", "The Fellowship of the Ring", "The Two Towers"]
    assert titles(search("?min_rating=4.7")) == expected


def test_min_rating_accepts_both_limits():
    assert search("?min_rating=0&limit=100") == ALL_BOOKS
    assert search("?min_rating=5&limit=100") == []


@pytest.mark.parametrize("value", ["-0.1", "5.1", "high"])
def test_min_rating_rejects_bad_values(value):
    assert_422(f"/books?min_rating={value}", "min_rating")


# GET /books: sort_by


@pytest.mark.parametrize("field", ["title", "author", "rating", "year"])
def test_sort_by(field):
    results = search(f"?sort_by={field}&limit=100")
    assert results == sorted(ALL_BOOKS, key=lambda book: book[field])


@pytest.mark.parametrize("value", ["price", "genre", "Title"])
def test_sort_by_rejects_values_outside_the_enum(value):
    assert_422(f"/books?sort_by={value}", "sort_by")


def test_sorting_does_not_change_the_stored_order():
    search("?sort_by=year")
    assert search("?limit=100") == ALL_BOOKS


# GET /books: limit


def test_limit_is_10_by_default():
    assert len(BOOKS) > 10
    assert search() == ALL_BOOKS[:10]


@pytest.mark.parametrize("limit", [1, 3, 100])
def test_limit(limit):
    assert search(f"?limit={limit}") == ALL_BOOKS[:limit]


@pytest.mark.parametrize("value", ["0", "-1", "101", "ten", "2.5"])
def test_limit_rejects_bad_values(value):
    assert_422(f"/books?limit={value}", "limit")


# GET /books: parameters together


def test_limit_is_applied_after_sorting():
    assert titles(search("?sort_by=year&limit=1")) == ["Pride and Prejudice"]


def test_all_parameters_together():
    results = search("?genre=mystery&min_rating=4.2&sort_by=year&limit=2")
    assert titles(results) == [
        "Murder on the Orient Express",
        "And Then There Were None",
    ]


# GET /books/authors/{author_id}/books


@pytest.mark.parametrize(("author_id", "name"), list(AUTHORS.items()))
def test_books_by_author(author_id, name):
    response = client.get(f"/books/authors/{author_id}/books")
    assert response.status_code == 200
    assert response.json() == [book for book in ALL_BOOKS if book["author"] == name]


def test_unknown_author_returns_404():
    assert_404("/books/authors/999/books", "Author not found")


def test_author_id_must_be_an_integer():
    assert_422("/books/authors/orwell/books", "author_id")


# Swagger UI


def test_all_three_endpoints_are_in_the_books_section():
    paths = client.get("/openapi.json").json()["paths"]
    tags = {
        f"{method.upper()} {path}": operation["tags"]
        for path, operations in paths.items()
        for method, operation in operations.items()
    }
    assert tags == {
        "GET /books": ["books"],
        "GET /books/{book_id}": ["books"],
        "GET /books/authors/{author_id}/books": ["books"],
    }
