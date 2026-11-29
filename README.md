# Personal Library API

Jodan Louis · CCIS 301 · Clark Atlanta University

This app keeps track of books in a SQLite file called library.db. Each book has an ID, a title, an author and a publication year. Covers and backups go in an Amazon S3 bucket.

## Run the project

Use Python 3.8 or newer (tested on 3.12). From this folder, run:

    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/docs to try the endpoints. The first run creates an empty database. To add a book, send POST /books/ with this JSON:

    {"title": "1984", "author": "George Orwell", "year": 1949}

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| POST | /books/ | Add a book and return its ID (201). |
| GET | /books/?skip=0&limit=2 | Get a page of books in ID order. |
| GET | /books/{book_id} | Look up one book. |
| PUT | /books/{book_id} | Replace the title, author and year. |
| DELETE | /books/{book_id} | Remove the book. |
| GET | /books/author/{author} | Find a full or partial author name, ignoring case. |
| GET | /books/year/{start_year}/{end_year} | Get books published in the range, including both end years. |
| POST | /books/{book_id}/cover | Upload a PNG or JPEG using a form-data file field named file. |

Years must be between 1800 and 2025. A missing ID returns 404. A year outside the allowed range returns 422.

## Typer client

Leave the server running and open a second terminal in this folder. Replace 1 with the ID printed by create-book.

    python client.py create-book --title "The Hobbit" --author "J.R.R. Tolkien" --year 1937
    python client.py get-books
    python client.py get-book --book-id 1
    python client.py update-book --book-id 1 --title "The Hobbit" --author "J.R.R. Tolkien" --year 1938
    python client.py delete-book --book-id 1

## Postman

Import docs/Personal_Library.postman_collection.json. Run the requests in order. The first request saves its new ID for the remaining requests. The collection creates and deletes its own sample book. The desktop client can reach localhost. If using a forwarded development port, change the collection's baseUrl to the address reachable from your client.

## S3 backup and covers

1. Create a private S3 bucket in your AWS account. Use a unique name and an AWS profile or lab role that can upload to that bucket.
2. In the terminal where you start the API, set the bucket and region (replace the example values). Use the same settings in the backup terminal.

       export LIBRARY_BUCKET=your-actual-bucket-name
       export AWS_DEFAULT_REGION=us-east-1

3. Start the API, add a book, and run the backup from the project folder.

       python backup_s3.py

4. Look for backups/library.db in the S3 console. Each run replaces that backup with a fresh snapshot. Covers use separate keys under covers/. The API returns a private S3 address for each uploaded cover. Keep account keys out of the repository.

The project report, test results and cloud verification status are in docs/description.docx.
