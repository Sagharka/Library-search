# Library Search API

A FastAPI project that searches a small library with validated path and query
parameters.

| File | What it is |
|---|---|
| `app/main.py` | Creates the app and includes the books router |
| `app/routers/books.py` | The `SortField` enum, the sample books, the author directory and the three endpoints |
| `tests/test_books.py` | Automated tests for the endpoints and every validation rule |
| `requirements.txt` | Python dependencies |

## How to run

Python 3.9 or newer. Run these in the project root (the folder that contains `app/`):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows, activate with `.venv\Scripts\activate` instead.

Then open the Swagger UI at <http://127.0.0.1:8000/docs>.

## Endpoints

| Endpoint | What it does | Status codes |
|---|---|---|
| `GET /books` | Searches and filters the books | 200, 422 |
| `GET /books/{book_id}` | Returns one book | 200, 404, 422 |
| `GET /books/authors/{author_id}/books` | Lists all books by one author | 200, 404, 422 |

Query parameters for `GET /books`, all optional:

| Parameter | Rule | Default |
|---|---|---|
| `genre` | Matches the whole genre name, upper or lower case | no filter |
| `min_rating` | Number from 0.0 to 5.0 | 0.0 |
| `sort_by` | `title`, `author`, `rating` or `year`, in ascending order | no sorting |
| `limit` | Integer from 1 to 100 | 10 |

The books are filtered first, then sorted, and then cut to the limit.

Author IDs: 1 George Orwell, 2 Jane Austen, 3 J.R.R. Tolkien, 4 Agatha Christie,
5 Frank Herbert.

## Try it

With the server running, open these in a browser:

| URL | Result |
|---|---|
| <http://127.0.0.1:8000/books?genre=FANTASY&sort_by=rating> | Three fantasy books, lowest rating first |
| <http://127.0.0.1:8000/books/authors/4/books> | Three books by Agatha Christie |
| <http://127.0.0.1:8000/books?sort_by=price> | 422: not one of the `SortField` values |
| <http://127.0.0.1:8000/books?min_rating=6> | 422: the highest value is 5 |
| <http://127.0.0.1:8000/books/authors/999/books> | 404: author not found |

## Run the tests

```bash
python -m pytest
```
